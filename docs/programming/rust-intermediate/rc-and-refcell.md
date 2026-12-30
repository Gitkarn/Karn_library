# 13. Rc·RefCell

예상 소요 50분 · 선행 지식 [01강 소유권·이동 심화](ownership-and-partial-moves.md), [02강 참조·라이프타임](references-and-lifetimes.md), [12강 Box](box.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    `Rc<T>`는 한 스레드에서 값의 소유권을 공유하고, `RefCell<T>`는 그 값의 읽기와 쓰기가 겹쳐도 되는지 실행 중에 검사합니다.

## 이번 강의의 목표

- `Rc::clone`과 핸들 이동에서 강한 참조의 개수가 어떻게 달라지는지 설명한다.
- `Rc<RefCell<T>>`로 공유하는 값을 갱신하고 다른 소유자에게서 같은 값을 읽는다.
- 빌림이 겹칠 때 생기는 패닉을 재현하고, `try_borrow_mut`과 가드의 범위로 복구한다.

## 먼저 예측해 보기

`Rc<RefCell<i32>>`를 복제하고 복제본으로 숫자에 3을 더합니다. 원래 핸들로 읽으면 어떤 값이 나올까요? 원래 핸들의 읽기 가드를 잡은 상태라면 같은 덧셈이 성공할까요?

## 이론 1. 강한 참조를 세어 공유 소유권 관리하기

```rust
--8<-- "examples/rust-intermediate/rc-and-refcell/demo.rs:owners"
```

`Rc::new`는 새 값을 소유하는 핸들 하나를 만듭니다. `Rc::clone(&first)`는 같은 할당을 가리키는 강한 핸들을 추가합니다. `Rc::strong_count(&first)`는 이 시점에 2입니다. 핸들을 새 변수로 이동하면 기존 소유자를 옮기므로 이 수는 그대로입니다.

`drop(second)`로 핸들 하나를 소비하면 강한 참조 수는 1이 됩니다. 마지막 강한 핸들이 해제될 때 내부 값이 소멸합니다. 서로를 강하게 소유하는 순환 구조에서는 외부 핸들이 사라져도 강한 참조 수가 0이 되지 않을 수 있습니다. 소유하지 않는 역방향 링크에는 `Weak<T>`를 사용할 수 있고, `upgrade()`로 아직 값이 있는지 확인합니다.

!!! warning "흔한 오해"
    `Rc::clone`은 내부 값의 복사본을 만들지 않습니다. `Rc<T>`는 한 스레드 안에서 쓰는 타입입니다. 스레드 간 공유가 필요하면 `Arc<T>`와 데이터에 맞는 동기화 방식을 함께 검토합니다.

## 이론 2. 공유 핸들에서 내부 값 빌리기

```rust
--8<-- "examples/rust-intermediate/rc-and-refcell/demo.rs:mutation"
```

`second.borrow_mut()`는 `RefCell` 안의 정수에 쓰기 가드 `RefMut<i32>`를 반환합니다. `*`로 가드가 가리키는 정수를 갱신합니다. 이 문장의 임시 쓰기 가드는 문장 끝에서 해제됩니다. 다음 줄에서 `first.borrow()`가 읽기 가드를 얻고 같은 정수 5를 보여 줍니다.

`borrow()`가 반환하는 `Ref<T>`와 `borrow_mut()`가 반환하는 `RefMut<T>`는 빌림 상태를 관리하는 가드입니다. 둘 다 셀에 대한 공유 참조에서 요청할 수 있습니다. 공유 참조 뒤에서 내부 상태를 바꿀 수 있는 이 성질을 내부 가변성이라고 부릅니다.

!!! warning "흔한 오해"
    공유 소유권과 내부 가변성은 다른 역할입니다. 여러 소유자가 있는 `Rc<T>`에서는 내부 값의 `&mut T`를 바로 얻을 수 없습니다. 여기서는 `RefCell`이 내부 값에 대한 빌림을 관리합니다.

## 이론 3. 가드가 살아 있는 동안 빌림 충돌 처리하기

```rust
--8<-- "examples/rust-intermediate/rc-and-refcell/demo.rs:guards"
```

읽기 가드는 여러 개 공존할 수 있습니다. 쓰기 가드를 얻으려면 살아 있는 읽기와 쓰기 가드가 모두 없어야 합니다. 쓰기 가드가 있는 동안에는 읽기 요청도 충돌합니다. `borrow`와 `borrow_mut`는 충돌 시 패닉하고, `try_borrow`와 `try_borrow_mut`는 `Err`를 반환합니다.

예제는 `reading`이 살아 있을 때 쓰기를 시도한 뒤, `drop(reading)`으로 읽기 가드를 해제해 다시 시도합니다. 새 쓰기 가드 `writing`은 `if let` 블록을 나갈 때 반납됩니다.

!!! warning "흔한 오해"
    변수의 마지막 사용이 끝난 뒤에도 이름을 붙인 가드는 일반적으로 스코프를 벗어날 때까지 유지됩니다. 가드를 일찍 반납하려면 짧은 블록을 쓰거나 가드를 `drop`에 넘깁니다. 다른 읽기 가드가 살아 있다면 쓰기는 여전히 실패합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/rc-and-refcell/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/rc-and-refcell/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/rc-and-refcell/demo.expected"
```

### 읽기와 쓰기의 충돌 재현하고 복구하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/rc-and-refcell/borrow_conflict.rs --out-dir target
./target/borrow_conflict
```

```rust
--8<-- "examples/rust-intermediate/rc-and-refcell/borrow_conflict.rs"
```

빌드는 성공하지만 실행 중 `borrow_mut()`에서 패닉합니다. 표준 오류에서 다음 문구를 찾습니다. 아래 출력문에는 도달하지 않습니다.

```text
--8<-- "examples/rust-intermediate/rc-and-refcell/borrow_conflict.panic"
```

`try_borrow_mut()`으로 충돌을 확인한 뒤, 필요한 값만 복사하고 읽기 가드를 반납합니다. 두 번째 시도에서는 이 코드가 가진 유일한 읽기 가드를 이미 해제했습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/rc-and-refcell/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/rc-and-refcell/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/rc-and-refcell/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/rc-and-refcell/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 공유 로그에 짧은 메시지를 넣는 코드를 완성합니다.

```rust
--8<-- "examples/rust-intermediate/rc-and-refcell/practice_starter.rs"
```

### 1단계 · 가변 빌림이 성공할 때 메시지 추가하기

`append(log, message)`의 더미 코드를 지웁니다. 쓰기 가드를 얻으면 벡터에 메시지를 넣고 `true`를 반환합니다. 가드가 있어 실패하면 로그에 손대지 않고 `false`를 반환합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/rc-and-refcell/practice_solution.rs:append"
    ```

### 2단계 · 두 핸들로 같은 로그 공유하기

`first`를 복제해 `second`를 만듭니다. 두 핸들로 각각 `start`, `finish`를 추가하고 첫 핸들에서 삽입 순서대로 두 메시지를 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/rc-and-refcell/practice_solution.rs:share"
    ```

    시작 파일에 이미 만든 `first`를 사용하세요. 두 호출에서 받은 쓰기 가드는 각각 `append` 안에서 반납됩니다.

### 3단계 · 실패 뒤 읽기 가드 반납하고 재시도하기

`first`의 읽기 가드를 유지한 채 `second`로 `retry`를 추가합니다. 반환값과 벡터를 검사한 후 가드를 반납하고 같은 요청을 다시 실행합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/rc-and-refcell/practice_solution.rs:retry"
    ```

    시작 파일의 `let _ = (first, append);`를 제거합니다. 첫 요청은 아무것도 추가하지 않으므로 두 번째 요청 뒤에 `retry`는 한 번만 들어 있습니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-intermediate/rc-and-refcell/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. Rc::clone으로 만든 두 핸들은 어느 값을 가리키나요?"
    ??? success "정답과 해설"
        둘 다 같은 할당의 값을 가리킵니다. 강한 참조 수가 하나 늘어납니다.

??? question "Q2. let moved = first;는 강한 참조 수를 바꾸나요?"
    ??? success "정답과 해설"
        기존 핸들을 `moved`로 이동하므로 참조 수는 그대로입니다.

??? question "Q3. 같은 RefCell에서 읽기 가드를 두 개 유지할 수 있나요?"
    ??? success "정답과 해설"
        쓰기 가드가 없다면 읽기 가드를 여러 개 유지할 수 있습니다.

??? question "Q4. 읽기 가드가 있을 때 try_borrow_mut이 돌려주는 값은 무엇인가요?"
    ??? success "정답과 해설"
        `Err`를 돌려줍니다. 같은 상황에 `borrow_mut`을 호출하면 패닉합니다.

??? question "Q5. 읽기 가드 두 개 중 하나만 반납해도 쓰기가 가능한가요?"
    ??? success "정답과 해설"
        남은 읽기 가드도 반납해야 합니다. 살아 있는 읽기나 쓰기 가드가 하나라도 있으면 쓰기 가드를 얻을 수 없습니다.

## 한 장 요약

- `Rc::clone`은 같은 값을 가리키는 강한 핸들을 추가합니다.
- `RefCell`의 가드로 빌리며, 여러 읽기와 단독 쓰기를 실행 중에 구분합니다.
- `try_borrow_mut`으로 충돌을 값으로 받고, 읽기 가드를 모두 반납한 뒤 쓰기를 재시도합니다.
- [14강 테스트·문서화](testing-and-documentation.md)에서 성공과 실패를 세 종류의 테스트로 검사합니다.
- [심화 03강 Cell·RefCell 내부 가변성](../rust-advanced/cell-and-refcell.md)에서 값 교체와 런타임 빌림을 비교합니다.

## 더 읽기

- [Rust Book · Rc로 소유권 공유하기](https://doc.rust-lang.org/book/ch15-04-rc.html)
- [Rust Book · RefCell과 내부 가변성](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html)
- [Rust Book · 순환 참조와 Weak](https://doc.rust-lang.org/book/ch15-06-reference-cycles.html)
- [표준 라이브러리 · RefCell::try_borrow_mut](https://doc.rust-lang.org/std/cell/struct.RefCell.html#method.try_borrow_mut)
