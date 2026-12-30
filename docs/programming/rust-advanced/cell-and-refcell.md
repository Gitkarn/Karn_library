# 03. Cell·RefCell 내부 가변성

예상 소요 55분 · 선행 지식 [중급 13강 Rc·RefCell](../rust-intermediate/rc-and-refcell.md), [심화 02강 Drop](drop-and-resource-management.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    공유 참조 뒤의 상태를 바꿀 때 값을 통째로 교체하려면 `Cell`, 내부 값을 빌리면서 부분을 갱신하려면 `RefCell`을 사용합니다.

## 이번 강의의 목표

- `Cell::get`의 `Copy` 조건과 `replace`·`take`의 소유권 이동을 구분한다.
- `RefCell`의 읽기 가드와 쓰기 가드가 충돌하는 조건을 두 방향에서 확인한다.
- 읽기 가드를 해제한 뒤 쓰기를 재시도하고 실패한 시도가 데이터에 영향을 주지 않았음을 검사한다.

## 먼저 예측해 보기

공유 참조에서 정수 카운터를 갱신할 때 정수의 공유 참조를 계속 들고 있을 필요가 있을까요? 같은 방법으로 벡터 중간의 요소를 바꾸려면 어떤 접근이 필요할까요?

## 이론 1. Cell에서 값을 복사하거나 교체하기

```rust
--8<-- "examples/rust-advanced/cell-and-refcell/demo.rs:copy"
```

[중급 13강](../rust-intermediate/rc-and-refcell.md)에서는 두 `Rc` 핸들이 하나의 `RefCell`을 소유했습니다. 여기서는 소유자는 그대로 두고 필드 하나를 공유 참조로 어떻게 갱신하는지 비교합니다. `Cell::get`은 `T: Copy`일 때 현재 값을 복사합니다. `set`은 새 값으로 교체합니다. 두 호출 사이에 기존 값에 대한 참조를 만들 필요가 없습니다.

!!! warning "흔한 오해"
    `Cell<T>`의 타입 매개변수 전체에 `Copy`가 필요한 것은 아닙니다. `Cell<String>`도 만들 수 있으며, `String`을 꺼낼 때는 복사 대신 교체나 소비를 사용합니다.

## 이론 2. Copy가 아닌 값을 이동시키기

```rust
--8<-- "examples/rust-advanced/cell-and-refcell/demo.rs:replace"
```

`replace(new)`는 새 값을 넣고 이전 값의 소유권을 반환합니다. `take()`는 `T: Default`일 때 기본값을 넣고 이전 값을 꺼냅니다. 예제의 `String::default()`는 빈 문자열입니다. `into_inner()`는 셀을 소비하면서 마지막 값을 꺼냅니다. `&mut Cell<T>`를 이미 확보한 경우에는 `get_mut()`로 `&mut T`를 얻는 방법도 있습니다.

!!! warning "흔한 오해"
    공유 참조 `&Cell<T>`에서 기존 값에 대한 일반 참조를 돌려주면 참조가 살아 있는 동안 교체할 수 있어 문제가 됩니다. 예제의 접근은 복사본이나 소유값을 반환하므로 계속 들고 있어도 이후 교체와 충돌하지 않습니다.

## 이론 3. RefCell에서 가드의 범위 정하기

```rust
--8<-- "examples/rust-advanced/cell-and-refcell/demo.rs:guards"
```

`RefCell`은 이미 저장된 벡터에 요소를 추가하는 것처럼 내부 값을 빌려 작업할 때 유용합니다. `borrow()`가 만든 읽기 가드는 여러 개 공존합니다. `borrow_mut()`가 만든 쓰기 가드는 단독이어야 합니다. 실행 중 충돌하면 두 메서드는 패닉하고, `try_borrow()`와 `try_borrow_mut()`는 오류를 반환합니다. 가드를 스코프나 `drop`으로 반환한 뒤 다시 시도할 수 있습니다.

!!! warning "흔한 오해"
    `let read = items.borrow();`처럼 가드에 이름을 붙이면 마지막으로 `read`를 사용한 이후에도 가드가 스코프 끝까지 남을 수 있습니다. 아래 복구 예제처럼 다음 작업에 필요한 정보만 추출하고 가드를 먼저 해제하세요. `Cell`과 `RefCell`의 이 공유 방식은 한 스레드 내에서 사용합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-advanced/cell-and-refcell/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/cell-and-refcell/demo.rs"
```

```text
--8<-- "examples/rust-advanced/cell-and-refcell/demo.expected"
```

### 실행 중 빌림 충돌 재현하기

읽기 가드가 살아 있는 상태에서 `borrow_mut()`가 실행됩니다. 컴파일은 성공하고 실행에서 패닉합니다. 마지막 출력에는 도달하지 않습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/cell-and-refcell/borrow_conflict.rs --out-dir target
./target/borrow_conflict
```

```rust
--8<-- "examples/rust-advanced/cell-and-refcell/borrow_conflict.rs"
```

```text
--8<-- "examples/rust-advanced/cell-and-refcell/borrow_conflict.panic"
```

### 가드를 반납한 뒤 재시도하기

`try_borrow_mut()`의 실패를 값으로 확인합니다. 기존 문자열의 바이트 길이를 복사하고 이 예제의 유일한 읽기 가드를 반납한 다음 다시 씁니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/cell-and-refcell/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/cell-and-refcell/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/cell-and-refcell/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/cell-and-refcell/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 같은 공유 참조의 로그 항목과 성공 카운터를 함께 갱신합니다. 작업을 거부할 때 두 상태가 함께 유지되어야 합니다.

```rust
--8<-- "examples/rust-advanced/cell-and-refcell/practice_starter.rs"
```

### 1단계 · 쓰기를 얻은 경우에만 추가하기

`append` 안의 자리 표시 코드를 교체합니다. 쓰기 가드를 얻으면 메시지를 벡터의 소유값으로 추가하고 성공 횟수를 갱신합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/cell-and-refcell/practice_solution.rs:append"
    ```

    이 로그는 항목을 지우지 않으므로 성공 횟수는 벡터 길이와 같습니다. 쓰기를 못 얻었을 때는 두 필드를 모두 그대로 둡니다.

### 2단계 · 가드를 유지한 채 충돌 확인하기

`main`의 기존 `reading`을 유지하고 `start` 추가가 거부되는지 확인합니다. 항목 수와 카운터를 검사한 후 가드를 반납합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/cell-and-refcell/practice_solution.rs:conflict"
    ```

    읽기 가드가 가리키는 벡터는 여전히 비어 있습니다. 마지막 줄의 기존 `drop(reading)`은 한 번만 남깁니다.

### 3단계 · 같은 요청을 다시 실행하기

가드를 반납하고 `start`를 다시 추가한 뒤 `finish`도 추가합니다. `let _ = Journal::append;`를 제거하고 두 상태를 확인합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/cell-and-refcell/practice_solution.rs:retry"
    ```

    실패한 첫 요청은 반영되지 않았으므로 카운터는 2이고, 각 메시지는 한 번씩만 들어 있습니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/cell-and-refcell/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. Cell에서 get으로 가져온 정수는 이후 set의 영향을 받나요?"
    ??? success "정답과 해설"
        `get`은 정수를 복사합니다. 셀을 갱신해도 앞에서 얻은 복사본은 그대로입니다.

??? question "Q2. Cell<String>에서 이전 문자열의 소유권을 어떻게 얻나요?"
    ??? success "정답과 해설"
        `replace`에 새 문자열을 넘기면 이전 문자열을 얻습니다. 빈 문자열로 교체하는 경우는 `take`를 쓸 수 있습니다.

??? question "Q3. RefCell에 읽기 가드 두 개가 동시에 있을 수 있나요?"
    ??? success "정답과 해설"
        쓰기 가드가 없는 동안에는 공유 읽기 가드를 여러 개 얻을 수 있습니다.

??? question "Q4. 읽기 가드 두 개에서 한 개만 drop하면 try_borrow_mut이 성공하나요?"
    ??? success "정답과 해설"
        남은 읽기 가드가 여전히 쓰기와 충돌하므로 `Err`를 반환합니다. 모든 읽기 가드가 반납된 뒤 재시도합니다.

??? question "Q5. 쓰기 가드를 유지하는 중에 try_borrow의 결과는 무엇인가요?"
    ??? success "정답과 해설"
        쓰기 가드가 단독 접근 중이므로 읽기 요청도 `Err`입니다. 가드를 반납하면 다시 읽을 수 있습니다.

## 한 장 요약

- `Cell`에서 복사하거나 값을 통째로 교체하고, `RefCell`에서 내부 값을 가드로 빌립니다.
- `try_borrow` 계열은 런타임 충돌을 오류로 돌려줍니다. 현재 가드의 스코프를 관리하면 충돌 후 다시 접근할 수 있습니다.
- [04강 Send·Sync](send-and-sync.md)에서 셀의 소유권 이동과 공유 참조 전달을 컴파일러가 다르게 검사하는 이유를 봅니다.

## 더 읽기

- [표준 라이브러리 · std::cell](https://doc.rust-lang.org/std/cell/index.html)
- [표준 라이브러리 · Cell](https://doc.rust-lang.org/std/cell/struct.Cell.html)
- [표준 라이브러리 · RefCell](https://doc.rust-lang.org/std/cell/struct.RefCell.html)
- [Rust Book · 내부 가변성](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html)
