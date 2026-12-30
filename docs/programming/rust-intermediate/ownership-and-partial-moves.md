# 01. 소유권·이동 심화

예상 소요 30분 · 선행 지식 [입문 03강 이동](../rust/ownership-and-move.md), [05강 구조체와 메서드](../rust/structs-and-methods.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    구조체에서 소유한 값을 꺼낼 때는 필드의 타입과 추출 방식을 확인해 원래 자리에서 무엇을 계속 쓸 수 있는지 판단합니다.

## 이번 강의의 목표

- 구조체 필드를 부분 이동한 뒤 접근할 수 있는 필드를 구분한다.
- `Copy`, `clone()`, 빌림 중 필요한 방식을 고른다.
- `Drop`을 구현한 구조체에서 필드 이동이 막히는 이유를 설명하고 코드를 고친다.

## 먼저 예측해 보기

[준비 실습](preparation.md)의 주문 수량에 소유한 상품 라벨을 더했습니다. 아래에서 어느 출력까지 컴파일될까요?

```rust
--8<-- "examples/rust-intermediate/ownership-and-partial-moves/partial_move_error.rs:12:16"
```

## 이론 1. 필드만 이동한 뒤 남는 것

입문에서 `let b = a;`로 `String` 전체를 옮겼습니다. 이번에는 `let label = order.label;`에서 `String` 필드만 옮깁니다. 이를 **부분 이동**이라고 합니다. 구조 분해에서도 값으로 묶은 필드 중 `Copy`가 아닌 타입은 이동합니다. 그 뒤 `order.quantity`처럼 이동하지 않은 필드는 개별적으로 쓸 수 있습니다. 이동한 `order.label`을 읽거나 `&order`를 만들거나 `&self` 메서드로 전체 구조체를 빌리는 것은 막힙니다.

!!! warning "흔한 오해"
    `println!("{order:?}")`는 전체 구조체를 빌립니다. 포매팅이 소유권을 소비하지 않더라도 이미 비어 있는 필드가 있으므로 E0382가 발생합니다.

## 이론 2. 복사·복제·빌림의 선택

| 필요한 것 | 표현 | 원래 필드 |
|---|---|---|
| 값을 다른 변수로 넘김 | `let label = order.label;` | `String`은 이동 |
| 수량 값 하나를 더 얻음 | `let n = order.quantity;` | `u32`는 `Copy`이므로 유지 |
| 독립적으로 수정할 문자열 | `let label = order.label.clone();` | `String`이 유지되고 별도 문자열을 소유 |
| 원래 문자열을 읽을 참조 | `let label = order.label.as_str();` | `String`은 그대로 있고 `label`은 `&str` |

구조 분해에서 `ref sku`는 필드를 공유 참조로 묶습니다. 아래 예제에서는 `&String`을 얻습니다. `Copy`는 대입과 같은 값 사용에서 암묵적으로 일어나며, 직접 정의한 타입에 `Copy`를 구현하려면 모든 필드가 `Copy`여야 하고 타입 자체도 `Clone`을 구현해야 합니다. 예를 들어 정수 필드만 있는 구조체에 `#[derive(Clone, Copy)]`를 붙일 수 있습니다.

!!! warning "흔한 오해"
    `clone()`의 비용과 결과는 타입에 따라 달라집니다. `String::clone`은 문자열 내용을 복제합니다. 읽기만 한다면 `as_str()`로 기존 내용을 빌릴 수 있습니다.

## 이론 3. Drop을 구현한 구조체

`impl Drop for Ticket`은 값이 정리될 때 호출될 `fn drop(&mut self)`를 정의합니다. Rust는 이 메서드가 완전한 `Ticket`을 받을 수 있도록 `Ticket`에서 `String` 같은 비-`Copy` 필드를 직접 이동하는 것을 금지합니다(E0509). 이는 `drop` 본문이 실제로 어느 필드를 읽는지와 무관합니다. 필드를 빌리거나 복제할 수 있고, `Copy` 필드를 값으로 읽는 동작은 복사입니다.

!!! warning "흔한 오해"
    `Order`에 `String` 필드가 있어도 `Order` 자체가 `Drop`을 구현하지 않으면 이 제약에 걸리지 않습니다. 이동한 필드는 새 소유자가 정리하고 남아 있는 필드는 각자의 정리 시점에 정리됩니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/ownership-and-partial-moves/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/ownership-and-partial-moves/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/ownership-and-partial-moves/demo.expected"
```

`label`만 이동합니다. `sku`는 빌리고 `quantity`는 복사하므로 두 필드는 `order`에도 남습니다. 복제한 `sku_copy`에 접미사를 붙여도 `order.sku`는 그대로입니다.

### 별도로 컴파일 실패 확인하기

아래 명령은 각각 실패합니다. 첫 번째는 마지막 줄에서 전체 `order`를 빌리려 하고, 두 번째는 `Ticket`에서 필드를 직접 이동하려 합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/ownership-and-partial-moves/partial_move_error.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/ownership-and-partial-moves/drop_field_error.rs --out-dir target
```

```rust
--8<-- "examples/rust-intermediate/ownership-and-partial-moves/partial_move_error.rs"
```

```text
error[E0382]: borrow of partially moved value: `order`
```

```rust
--8<-- "examples/rust-intermediate/ownership-and-partial-moves/drop_field_error.rs"
```

```text
error[E0509]: cannot move out of type `Ticket`, which implements the `Drop` trait
```

2단계에서 `order.label`을 빌려 전체 구조체에 접근하고, 3단계에서는 `Ticket`의 라벨을 복제해 두 실패를 복구합니다.

## 직접 해 보기

`examples/rust-intermediate/ownership-and-partial-moves/practice_starter.rs`를 `target/practice.rs`로 복사해 편집합니다. `new_order`는 준비 실습과 같은 `trim().parse()`를 사용합니다. 입력은 고정된 숫자 문자열이므로 이 실습에서는 `expect`로 결과를 꺼냅니다.

```rust
--8<-- "examples/rust-intermediate/ownership-and-partial-moves/practice_starter.rs"
```

### 1단계 · 라벨만 이동

첫 번째 주문의 수량을 복사하고 라벨을 이동합니다. 이동한 라벨, 복사한 수량, 원래 주문에 남은 수량을 출력합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/ownership-and-partial-moves/practice_solution.rs:move"
    ```

### 2단계 · 주문 전체를 다시 읽기

두 번째 주문에서 라벨을 빌려 전체 주문과 함께 출력합니다. 이어서 독립적으로 수정할 라벨을 만들어 원본과 비교합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/ownership-and-partial-moves/practice_solution.rs:borrow_clone"
    ```

### 3단계 · 정리 후에도 라벨 쓰기

`ticket`을 안쪽 블록에 만들고 라벨을 복제합니다. 블록에서 `Drop`이 메시지를 출력한 뒤 바깥에서 복제본을 사용합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/ownership-and-partial-moves/practice_solution.rs:drop"
    ```

편집본은 `rustc --edition 2024 -D warnings target/practice.rs --out-dir target`으로 컴파일하고 `./target/practice`로 실행합니다. 전체 답안도 실행해 출력과 비교합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/ownership-and-partial-moves/practice_solution.rs --out-dir target
./target/practice_solution
```

```text
--8<-- "examples/rust-intermediate/ownership-and-partial-moves/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. String 필드를 옮긴 Order에서 무엇을 읽을 수 있나요?"
    A) 이동한 라벨  B) 남은 수량  C) 구조체 전체  D) 모두

    ??? success "정답과 해설"
        **B**. 부분 이동은 해당 필드에만 일어납니다. 구조체 전체를 빌리려면 모든 필드가 있어야 합니다.

??? question "Q2. 수량 필드가 u32이면 대입 뒤 값은 어떻게 되나요?"
    `let n = order.quantity;` 다음에 `n`과 `order.quantity`를 둘 다 출력할 수 있나요?

    ??? success "정답과 해설"
        둘 다 출력할 수 있습니다. `u32`는 `Copy`여서 대입은 원래 필드를 비우지 않습니다.

??? question "Q3. 편집할 라벨을 따로 만들려면 어떻게 하나요?"
    원래 주문을 계속 사용하면서 새 라벨 끝에 `!`를 붙입니다.

    ??? success "정답과 해설"
        `let mut edited = order.label.clone();`로 `String`을 복제하고 `edited.push('!');`를 호출합니다. 원본 내용은 그대로입니다.

??? question "Q4. drop 본문이 비어 있으면 Ticket의 String 필드를 꺼낼 수 있나요?"
    값으로 바인딩하는 경우를 생각해 봅니다.

    ??? success "정답과 해설"
        꺼낼 수 없습니다. `Drop`을 구현했다는 사실만으로도 직접 이동은 E0509가 됩니다. 참조만 필요하면 `ticket.label.as_str()`로 빌립니다.

??? question "Q5. 모든 필드가 Copy면 구조체도 자동으로 Copy인가요?"
    `struct Quantity(u32);`를 예로 판단합니다.

    ??? success "정답과 해설"
        구조체에도 `Copy`와 `Clone` 구현이 필요합니다. 이 예에서는 `#[derive(Clone, Copy)]`로 둘을 추가할 수 있습니다.

## 한 장 요약

- 필드를 부분 이동하면 해당 필드와 구조체 전체를 사용할 수 없습니다. 이동하지 않은 필드는 개별적으로 접근합니다.
- `Copy`는 값 사용에서 암묵적으로 복사하고, `clone()`은 호출한 타입의 규칙에 따라 복제합니다.
- 읽을 때는 빌리고 독립적으로 소유하고 편집해야 할 때는 필요한 값만 복제합니다.
- `Drop` 구현이 있는 구조체에서 비-`Copy` 필드를 직접 이동하면 E0509가 발생합니다.
- 다음 [02강 참조·라이프타임](references-and-lifetimes.md)에서는 빌린 문자열을 함수가 돌려줄 때 호출자가 어디까지 쓸 수 있는지 확인합니다.

## 더 읽기

- [Rust By Example · 부분 이동](https://doc.rust-lang.org/rust-by-example/scope/move/partial_move.html)
- [Rust 표준 라이브러리 · Copy](https://doc.rust-lang.org/std/marker/trait.Copy.html)
- [Rust 오류 코드 · E0509](https://doc.rust-lang.org/error_codes/E0509.html)
