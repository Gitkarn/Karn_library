# 12. Box

예상 소요 50분 · 선행 지식 [입문 05강 구조체와 메서드](../rust/structs-and-methods.md), [입문 06강 열거형과 match](../rust/enums-and-match.md), [01강 소유권·이동 심화](ownership-and-partial-moves.md), [03강 제네릭](generics.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    `Box<T>`로 다음 리스트를 소유하면 재귀 타입의 크기를 정할 수 있고, 빌린 참조로 순회하면 원래 리스트를 계속 쓸 수 있습니다.

## 이번 강의의 목표

- `Box::new`로 값을 소유하고, 박스의 이동과 내용의 빌림을 구분한다.
- 타입이 자신을 직접 포함할 때의 컴파일 오류를 읽고 간접 참조로 고친다.
- 빈 리스트와 여러 노드의 개수를 빌린 순회로 계산하고 깊은 리스트를 반복해서 해제한다.

## 먼저 예측해 보기

`enum List { Empty, Node(i32, List) }`에서 컴파일러는 `Node`에 몇 바이트를 마련해야 할까요? `Node`의 두 번째 필드를 `Box<List>`로 바꾸면 크기를 정할 수 있을까요?

## 이론 1. 힙에 값을 두고 소유권 이동하기

`Box<T>`는 값을 단독으로 소유하는 스마트 포인터입니다. 예제에서 `Box::new(42)`는 `i32`를 힙에 두고 박스를 돌려줍니다. `let owner = original;`은 박스의 소유권을 옮깁니다. 힙의 정수는 그 이동에서 복제되지 않습니다.

```rust
--8<-- "examples/rust-intermediate/box/demo.rs:ownership"
```

`as_ref()`는 내용을 `&i32`로 빌립니다. 예제의 `*owner`는 역참조이며, 출력에 쓰인 뒤에도 `owner`가 박스를 소유합니다. 박스가 소멸하면 값도 소멸하고 할당이 해제됩니다.

!!! warning "흔한 오해"
    내부 정수가 `Copy`여도 박스 자체는 `Copy`가 아닙니다. 이동 뒤에는 새 소유자 `owner`를 사용합니다. 크기가 0인 값에는 `Box::new`가 실제 힙 할당을 하지 않습니다.

## 이론 2. 간접 참조로 재귀 타입 정의하기

`Node(i32, List)`는 다음 `List` 전체를 필드에 직접 담습니다. `List`는 그 안에서 다시 `Node`가 될 수 있으므로 이 정의에는 유한한 크기를 정할 수 없습니다. `Empty`는 데이터의 끝을 표현하지만, 타입의 크기를 정할 때는 `Node` 변형도 고려해야 합니다.

```rust
--8<-- "examples/rust-intermediate/box/demo.rs:list"
```

`Node(i32, Box<List>)`의 두 번째 필드는 크기가 정해진 박스입니다. 다음 `List`를 박스가 가리키므로 현재 `List`의 크기를 계산할 때 다음 노드의 크기를 펼칠 필요가 없습니다. `prepend(self, value)`는 기존 리스트를 받아 새 앞 노드의 꼬리로 옮깁니다.

!!! warning "흔한 오해"
    이 표현은 각 `Node`의 다음 링크를 박싱합니다. 직접 만든 맨 앞 `List` 자체의 저장 위치는 그 값을 어디에 두는지에 달려 있습니다. 구조체나 열거형의 정확한 바이트 수를 포인터 크기 하나만으로 정할 수는 없습니다.

## 이론 3. 빌린 순회와 소멸 깊이

```rust
--8<-- "examples/rust-intermediate/box/demo.rs:count"
```

`len(&self)`의 `current`는 `&List`입니다. `while let`은 현재 값이 `Node`일 때만 한 개를 세고, 빌린 `Box<List>`에서 `as_ref()`로 다음 `&List`를 얻습니다. 처음부터 `Empty`면 본문을 한 번도 실행하지 않아 0을 반환합니다. 노드가 `n`개이면 O(n) 시간과 O(1) 추가 공간으로 순회합니다.

!!! warning "흔한 오해"
    순회를 반복문으로 바꿔도 리스트의 기본 소멸은 다음 박스를 따라 연쇄적으로 진행됩니다. 매우 깊은 리스트는 소멸 중 스택이 넘칠 수 있습니다. 아래 실습은 꼬리의 소유권을 한 단계씩 꺼내며 해제합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/box/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/box/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/box/demo.expected"
```

```bash
rustc --edition 2024 -D warnings --test examples/rust-intermediate/box/demo.rs -o target/box_tests
./target/box_tests
```

한 노드와 여러 노드의 길이를 검사합니다. 빌린 순회를 두 번 실행한 다음 같은 리스트의 첫 값을 조회합니다.

### 직접 재귀가 있는 코드에서 진단 읽고 복구하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/box/inline_recursion.rs --out-dir target
```

```rust
--8<-- "examples/rust-intermediate/box/inline_recursion.rs"
```

아래 문자열로 크기 오류를 확인합니다.

```text
--8<-- "examples/rust-intermediate/box/inline_recursion.compile_fail"
```

두 번째 필드를 `Box<List>`로 감싸고, `Box::new(List::Empty)`로 끝을 소유하는 노드 하나를 만듭니다. `&list`를 매칭해 노드와 다음 링크를 빌립니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/box/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/box/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/box/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/box/practice_starter.rs`를 `target/practice.rs`로 복사합니다.

```rust
--8<-- "examples/rust-intermediate/box/practice_starter.rs"
```

### 1단계 · 앞에 노드 추가하기

`prepend(self, value)`를 추가합니다. 빈 리스트에 7, -2, 10을 이 순서로 추가해 첫 값이 10인 리스트를 만듭니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/box/practice_solution.rs:prepend"
    ```

    `self`가 새 박스로 이동하므로 반환된 리스트가 앞 노드와 기존 꼬리를 모두 소유합니다.

### 2단계 · 빌린 순회로 개수와 합계 구하기

`stats(&self) -> (usize, i64)`를 작성합니다. 빈 리스트의 `(0, 0)`, 한 노드의 `(1, 7)`, 여러 노드의 `(3, 15)`를 검사하고 같은 리스트를 두 번 순회합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/box/practice_solution.rs:stats"
    ```

    `value`는 빌린 `&i32`입니다. 이 실습은 부호 있는 값을 더하며, 각 값을 `i64`로 넓혀 누적합니다.

### 3단계 · 깊은 리스트를 반복해서 해제하기

값 1을 담은 노드 100,000개를 반복문으로 만듭니다. 개수와 합계를 계산한 뒤 `drop_iteratively(list)`를 호출하세요.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/box/practice_solution.rs:drop"
    ```

    패턴이 현재 노드의 `next`를 소유권과 함께 꺼냅니다. `*next`로 박스 안의 `List`를 옮겨 다음 반복에 넘깁니다. 꼬리를 통째로 소멸시키는 대신 한 단계씩 처리하며, `Empty`에서 종료합니다. 이 함수는 전달받은 리스트를 소비합니다. 어떤 경로로 소멸하든 반복 해제를 보장하려면 리스트를 소유하는 타입의 `Drop`에 같은 원리를 적용해야 합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/box/practice_solution.rs --out-dir target
./target/practice_solution
```

편집본은 `target/practice.rs`로 빌드하고 `./target/practice`를 실행합니다. 깊은 예제에는 반복 해제 함수를 사용합니다.

```text
--8<-- "examples/rust-intermediate/box/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. let owner = original 이후 어느 변수가 박스를 소유하나요?"
    ??? success "정답과 해설"
        `owner`가 소유합니다. 박스가 이동하며 힙의 값은 복제되지 않습니다.

??? question "Q2. List에 Empty가 있는데도 Node(i32, List)의 크기를 정할 수 없는 이유는 무엇인가요?"
    ??? success "정답과 해설"
        `Node`가 다시 `List` 전체를 직접 담습니다. 값이 `Empty`로 끝날 수 있어도 타입에는 직접 포함이 반복되므로 유한한 크기를 정할 수 없습니다.

??? question "Q3. 리스트가 Empty이면 len은 왜 0인가요?"
    ??? success "정답과 해설"
        `while let`의 `Node` 패턴과 일치하지 않아서 초기값 0을 그대로 반환합니다.

??? question "Q4. len 실행 뒤에도 같은 리스트를 사용할 수 있는 이유는 무엇인가요?"
    ??? success "정답과 해설"
        `len(&self)`는 공유 참조를 받습니다. `next.as_ref()`도 공유 참조를 돌려주므로 소유권은 호출자에게 남습니다.

??? question "Q5. 반복문으로 순회하면 깊은 리스트의 기본 소멸도 반복문으로 수행되나요?"
    ??? success "정답과 해설"
        기본 소멸은 별도로 동작하며 각 박스의 내용으로 이어집니다. 반복 해제 함수는 박스에서 다음 리스트를 옮겨 꺼내 이 연쇄 소멸을 피합니다.

## 한 장 요약

- `Box<T>`는 값을 단독으로 소유하고, 박스를 이동하면 그 소유권도 옮겨 갑니다.
- `Box<List>`를 쓰면 다음 리스트를 간접 참조할 수 있어 재귀 타입의 크기가 정해집니다.
- `&List`로 노드를 세면 리스트를 재사용할 수 있습니다. 깊은 리스트를 해제할 때는 기본 소멸의 호출 깊이도 고려합니다.
- 다음 13강 Rc·RefCell은 예정입니다. [중급 학습 경로](index.md#학습-경로)에서 이후 강의를 확인할 수 있습니다.

## 더 읽기

- [Rust Book · Box로 힙의 값 가리키기](https://doc.rust-lang.org/book/ch15-01-box.html)
- [표준 라이브러리 · Box](https://doc.rust-lang.org/std/boxed/struct.Box.html)
- [Rust 컴파일러 오류 설명 · E0072](https://doc.rust-lang.org/error_codes/E0072.html)
- [Rust Reference · 소멸자](https://doc.rust-lang.org/reference/destructors.html)
