# 04. Trait·다형성

예상 소요 40분 · 선행 지식 [입문 05강 구조체와 메서드](../rust/structs-and-methods.md), [중급 03강 제네릭](generics.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    각 타입에 공통 트레이트를 구현하고, 제네릭 호출은 구체 타입으로, 트레이트 객체 호출은 참조의 가상 메서드 테이블을 통해 메서드를 고릅니다.

## 이번 강의의 목표

- 한 줄 출력 형식을 제공하는 트레이트를 정의하고 서로 다른 두 타입에 구현한다.
- 제네릭 함수 호출과 `&dyn Trait` 배열 순회가 메서드 구현을 고르는 방식을 비교한다.
- 제네릭 메서드가 dyn 호환성에 미치는 영향을 설명하고 `Self: Sized`로 해당 메서드의 호출 대상을 제한한다.

## 먼저 예측해 보기

주문 `Order`와 재고 `Stock`에 같은 `line` 메서드를 구현하면 `[&order, &stock]`을 바로 배열로 만들 수 있을까요?

## 이론 1. 트레이트로 공통 동작 정의하기

`Output`은 한 줄을 `String`으로 만드는 동작을 정의합니다. 각 타입의 구현이 `line()` 본문을 제공합니다.

```rust
--8<-- "examples/rust-intermediate/traits-and-polymorphism/demo.rs:trait"
```

!!! warning "흔한 오해"
    이름이 같은 메서드가 있어도 트레이트를 쓰려면 각 타입에 `impl Output for …`를 작성합니다.

## 이론 2. 정적 디스패치와 트레이트 객체

`print_one<T: Output>(item: &T)`의 `T: Output`은 `T`에 `Output` 구현을 요구하는 바운드입니다. 컴파일러는 호출에 쓰인 구체 타입인 `Order`와 `Stock`에 맞춰 함수를 특수화합니다(단형화). 이렇게 컴파일 시점에 `line()` 구현을 선택하는 방식이 정적 디스패치입니다.

배열 타입을 `[&dyn Output; 2]`로 지정하면 두 참조가 공통 타입 `&dyn Output`으로 변환됩니다. 각 참조는 원본과 해당 타입의 가상 메서드 테이블(vtable)을 가리킵니다. 순회 중 `item.line()`이 테이블을 통해 구현을 고르는 방식이 동적 디스패치입니다.

| 비교 | `print_one<T: Output>(&T)` | `[&dyn Output; 2]`의 `line()` |
|---|---|---|
| 구현 선택 | 호출의 구체 타입으로 컴파일 시점에 결정 | 각 참조의 vtable을 통해 실행 시점에 결정 |
| 예제에서 전달하는 값 | 호출마다 `&Order` 또는 `&Stock` | 배열 두 칸이 모두 `&dyn Output` |
| 원본 소유권 | 호출자가 소유 | 호출자가 소유 |

!!! warning "흔한 오해"
    `&dyn Output` 변환에는 힙 할당이 필요 없습니다. 예제는 지역 변수의 공유 참조를 변환합니다.

## 이론 3. dyn 호환성의 조건

`fn line(&self) -> String`은 공유 참조 수신자를 받고, 타입 매개변수가 없으며, 반환 타입이 모든 구현에서 같습니다. `fn tagged<T: Display>(&self, tag: T) -> String`처럼 타입 매개변수가 있는 메서드까지 vtable로 호출할 수는 없습니다.

그 메서드에만 `where Self: Sized`를 붙여 트레이트 객체에서 호출할 수 있는 메서드에서 제외할 수 있습니다. 트레이트 자체의 `: Sized` 요구는 트레이트 전체를 dyn 호환 대상에서 제외합니다.

!!! warning "흔한 오해"
    복구 코드에서 `line()`은 트레이트 객체로, `tagged(8)`은 크기가 알려진 구체 타입 `Stock`으로 호출합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/traits-and-polymorphism/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/traits-and-polymorphism/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/traits-and-polymorphism/demo.expected"
```

두 방식 모두 각 타입에 구현된 같은 `line()`을 실행합니다.

### 컴파일 실패 확인하기

타입 표기가 없는 `[&order, &stock]`은 E0308을 냅니다. 위 예제의 `[&dyn Output; 2]` 표기가 변환 대상 타입을 지정합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/traits-and-polymorphism/mixed_array.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/traits-and-polymorphism/generic_method.rs --out-dir target
```

```rust
--8<-- "examples/rust-intermediate/traits-and-polymorphism/mixed_array.rs"
```

```text
error[E0308]: mismatched types
```

다음 파일은 `tagged`가 제네릭 메서드인 채로 `&dyn Output`을 만들려고 해 E0038이 발생합니다.

```rust
--8<-- "examples/rust-intermediate/traits-and-polymorphism/generic_method.rs"
```

```text
error[E0038]: the trait `Output` is not dyn compatible
```

`tagged`에만 `where Self: Sized`를 추가한 복구 예제에서 두 호출의 수신자를 구분해 봅니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/traits-and-polymorphism/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/traits-and-polymorphism/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/traits-and-polymorphism/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/traits-and-polymorphism/practice_starter.rs`를 `target/practice.rs`로 복사합니다.

```rust
--8<-- "examples/rust-intermediate/traits-and-polymorphism/practice_starter.rs"
```

### 1단계 · 공통 출력 구현하기

`Output`의 `line`을 두 타입에 구현합니다. 각 `println!`을 `order.line()`과 `stock.line()`의 결과를 출력하도록 바꿔 `order=pickup`, `stock=8`을 유지합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/traits-and-polymorphism/practice_solution.rs:implementations"
    ```

    `format!`은 원본을 빌려 소유한 `String`을 만듭니다.

### 2단계 · 제네릭 함수로 출력하기

`show<T: Output>`을 작성하고 `show(&order)`, `show(&stock)`으로 출력 코드를 바꿉니다. 각 줄 앞에 `one: `을 붙입니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/traits-and-polymorphism/practice_solution.rs:static"
    ```

    `Output` 조건으로 두 호출에서 모두 `line()`을 쓸 수 있습니다.

### 3단계 · 재고부터 배열로 출력하기

`&dyn Output` 배열에 재고, 주문 순으로 넣고 `queue: `를 붙여 출력합니다. 이후 `order.label`도 출력해 원본을 계속 사용할 수 있는지 확인합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/traits-and-polymorphism/practice_solution.rs:dynamic"
    ```

    참조를 순회한 뒤에도 주문과 재고는 기존 변수가 소유합니다.

`rustc --edition 2024 -D warnings target/practice.rs --out-dir target`으로 편집본을 빌드하고 `./target/practice`로 확인합니다. 다음 명령으로 답안도 실행할 수 있습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/traits-and-polymorphism/practice_solution.rs --out-dir target
./target/practice_solution
```

```text
--8<-- "examples/rust-intermediate/traits-and-polymorphism/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 두 타입의 line 본문은 같아야 하나요?"
    `Order`는 라벨을, `Stock`은 수량을 담습니다.

    ??? success "정답과 해설"
        각 구현은 다른 본문을 쓸 수 있습니다. 둘 다 `&self`를 받아 `String`을 반환한다는 트레이트 계약을 만족합니다.

??? question "Q2. print_one(&stock)에서 어떤 구현을 호출할지 언제 정하나요?"
    `print_one<T: Output>`의 호출입니다.

    ??? success "정답과 해설"
        컴파일 시점입니다. `T`가 `Stock`으로 정해지므로 컴파일러는 `Stock`의 `Output` 구현을 선택합니다.

??? question "Q3. 배열이 서로 다른 두 원본을 어떻게 참조하나요?"
    `let items: [&dyn Output; 2] = [&order, &stock];`을 생각합니다.

    ??? success "정답과 해설"
        두 항목을 공통 타입 `&dyn Output`으로 변환합니다. 호출 시 각 참조의 vtable이 해당 원본 타입의 구현을 가리킵니다.

??? question "Q4. tagged에 Self: Sized를 추가하면 dyn에서 tagged도 호출할 수 있나요?"
    `item: &dyn Output`과 `stock: Stock`을 비교합니다.

    ??? success "정답과 해설"
        `tagged`는 이 `Stock` 값에서 호출합니다. `Self: Sized`는 `tagged`를 트레이트 객체를 통해 호출할 수 있는 메서드에서 제외합니다.

??? question "Q5. print_one에서 T: Output을 지우면 line()을 호출할 수 있나요?"
    임의의 `T`에 `line`이 있다는 보장이 있는지 확인합니다.

    ??? success "정답과 해설"
        호출할 수 없습니다. `T: Output`이 `T`가 `line`을 제공한다는 조건을 컴파일러에 전달합니다.

## 한 장 요약

- 트레이트는 서로 다른 타입이 공유할 동작을 선언하고 각 구현이 본문을 제공합니다.
- 제네릭 함수의 `T: Output`은 사용할 동작을 보장하며 구체 타입별로 정적 디스패치합니다.
- `&dyn Output`을 사용하면 한 배열에서 다양한 구현을 빌리고 vtable로 동적 디스패치할 수 있습니다.
- 다음 [05강 Trait Bound·where](index.md#학습-경로)는 집필 예정입니다. `T: Output` 같은 조건을 여러 개 조합하고 긴 조건을 `where`로 정리하는 법을 다룹니다.

## 더 읽기

- [The Rust Programming Language · 트레이트로 공통 동작 정의하기](https://doc.rust-lang.org/book/ch10-02-traits.html)
- [The Rust Programming Language · 트레이트 객체와 동적 디스패치](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- [Rust Reference · 트레이트의 dyn 호환성](https://doc.rust-lang.org/reference/items/traits.html#dyn-compatibility)
