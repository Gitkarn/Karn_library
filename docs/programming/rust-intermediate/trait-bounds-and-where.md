# 05. Trait Bound·where

예상 소요 40분 · 선행 지식 [중급 03강 제네릭](generics.md), [04강 Trait·다형성](traits-and-polymorphism.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    트레이트 바운드는 제네릭 함수 본문이 쓸 동작과 호출 타입이 제공할 동작을 함께 명시합니다. 여러 타입의 조건은 `where`에서 타입별로 읽을 수 있습니다.

## 이번 강의의 목표

- 참조 두 개를 받아 더 큰 값을 비교하고 출력하는 제네릭 함수를 작성한다.
- 한 타입에 `+`로 조건을 묶고, 두 타입의 조건을 `where` 절에서 각각 적는다.
- 제네릭 본문에 바운드가 빠진 경우와 호출 타입이 바운드를 충족하지 못한 경우를 오류 위치에서 구분한다.

## 먼저 예측해 보기

`T: Ord`인 함수에서 두 값을 비교한 뒤 `println!("{winner}")`를 실행할 수 있을까요? 두 인자로 정수만 전달할 때도 같은 답인지 생각해 봅니다.

## 이론 1. 본문이 사용하는 동작을 바운드로 쓰기

`Ord`는 전체 순서를 제공하고 그 상위 트레이트인 `PartialOrd`를 통해 `>=`를 쓸 수 있습니다. `Display`는 `{}`로 사람이 읽을 출력을 만드는 트레이트입니다.

```rust
--8<-- "examples/rust-intermediate/trait-bounds-and-where/demo.rs:inline"
```

`left`와 `right`에 같은 `T`를 쓰므로 한 번의 호출에서 둘은 같은 타입의 값을 빌립니다. `winner`도 `&T`이므로 값을 옮기지 않습니다. 동점이면 왼쪽을 고릅니다.

!!! warning "흔한 오해"
    `+`로 이은 `Ord + Display`는 두 조건을 모두 요구합니다. `Ord`를 구현했다고 `Display`까지 생기는 것은 아닙니다. `f64`는 `NaN` 때문에 `Ord`를 구현하지 않습니다.

## 이론 2. where로 타입별 조건 정리하기

라벨 `L`은 표시만 하고 두 값 `T`는 비교해서 표시합니다. 타입 매개변수의 이름은 `<T, L>`에 선언하고, `where` 절에서 각 타입의 조건을 쉼표로 나눕니다.

```rust
--8<-- "examples/rust-intermediate/trait-bounds-and-where/demo.rs:where"
```

이 시그니처의 조건을 인라인으로 쓰면 `<T: Ord + Display, L: Display>`입니다. 두 표기에서 조건은 같습니다. `print_labeled_larger`가 `print_larger`를 호출할 때는 자신의 `T`가 `Ord + Display`라는 보장이 그대로 쓰입니다.

!!! warning "흔한 오해"
    `where`는 함수에 전달할 값의 조건을 실행 중 검사하는 문법이 아닙니다. 예제에서 라벨을 비교하지 않으므로 `L: Ord`까지 요구할 이유가 없습니다.

## 이론 3. 같은 오류 코드에서 문제 위치 찾기

| 오류 위치 | 무엇을 확인할까 | 이 강의의 복구 |
|---|---|---|
| 함수 본문의 `println!` | 시그니처가 임의의 `T`에 필요한 출력 동작을 보장하는가? | `T: Display` 조건을 추가한다. |
| `Score`를 넘기는 함수 호출 | 호출에 쓰인 구체 타입이 선언된 조건을 모두 구현했는가? | `Score`에 `Display`를 구현한다. |

두 경우 모두 E0277을 볼 수 있습니다. 진단에 나온 타입이 `T`인지 `Score`인지 확인하고, 오류의 밑줄과 `required by a bound in …` 안내가 어느 식과 함수 선언을 연결하는지 읽습니다.

!!! warning "흔한 오해"
    호출 인자로 `i32`를 넘겨도 제네릭 본문에 빠진 `Display` 조건은 보충되지 않습니다. 본문은 선언된 조건으로 허용되는 모든 `T`에서 성립해야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/trait-bounds-and-where/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/trait-bounds-and-where/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/trait-bounds-and-where/demo.expected"
```

### 컴파일 실패 확인하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/trait-bounds-and-where/missing_body_bound.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/trait-bounds-and-where/caller_missing_display.rs --out-dir target
```

첫 번째 파일은 정수로 호출하지만 본문의 형식 문자열에서 `T`의 `Display` 조건이 빠졌다는 진단을 받습니다.

```rust
--8<-- "examples/rust-intermediate/trait-bounds-and-where/missing_body_bound.rs"
```

```text
error[E0277]: `T` doesn't implement `std::fmt::Display`
```

두 번째 파일에서는 본문에 필요한 조건이 이미 있습니다. `Score`는 `derive`로 비교에 필요한 트레이트를 얻었지만, 호출 지점에서 `Score`의 `Display` 구현이 없다는 진단을 받습니다.

```rust
--8<-- "examples/rust-intermediate/trait-bounds-and-where/caller_missing_display.rs"
```

```text
error[E0277]: `Score` doesn't implement `std::fmt::Display`
note: required by a bound in `print_larger`
```

복구 파일은 함수에 `Ord + Display`를 적고 `Score`의 출력 형식을 구현합니다. `i32`와 `Score` 호출을 모두 실행합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/trait-bounds-and-where/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/trait-bounds-and-where/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/trait-bounds-and-where/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/trait-bounds-and-where/practice_starter.rs`를 `target/practice.rs`로 복사합니다.

```rust
--8<-- "examples/rust-intermediate/trait-bounds-and-where/practice_starter.rs"
```

### 1단계 · 두 값 중 작은 값 출력하기

`print_smaller`를 제네릭 함수로 만들고 정수 `9`와 `4`를 빌려 호출합니다. `<=`로 작은 값을 골라 `4`를 출력합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/trait-bounds-and-where/practice_solution.rs:smaller"
    ```

    `use std::fmt::Display;`를 추가하고 `print_smaller(&9, &4)`를 호출합니다. 비교 연산과 출력 자리표시자에 각각 `Ord`와 `Display`의 보장이 쓰입니다.

### 2단계 · 라벨의 조건 분리하기

`print_labeled_smaller`에 라벨을 추가하고 두 타입의 조건을 `where`에 적습니다. `"minimum"`을 라벨로 주어 `minimum: 4`를 출력합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/trait-bounds-and-where/practice_solution.rs:labeled"
    ```

    `print_labeled_smaller(&"minimum", &9, &4)`에서는 `L`이 `&str`이고 `T`가 정수 타입입니다. 라벨에 필요한 능력은 `Display` 하나입니다.

### 3단계 · 소유한 문자열 비교하기

같은 함수에 정수 라벨 `2`와 두 `String`의 참조를 전달합니다. 비교 결과를 출력한 뒤 원본 문자열 둘을 다시 출력합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/trait-bounds-and-where/practice_solution.rs:borrow"
    ```

    `amber`가 먼저이고 호출 뒤에도 두 문자열을 소유합니다.

`rustc --edition 2024 -D warnings target/practice.rs --out-dir target`으로 편집본을 빌드하고 `./target/practice`를 실행합니다. 완성 답안은 다음과 같이 확인합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/trait-bounds-and-where/practice_solution.rs --out-dir target
./target/practice_solution
```

```text
--8<-- "examples/rust-intermediate/trait-bounds-and-where/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. T: Ord만 선언하면 비교와 중괄호 출력이 모두 가능한가요?"
    예제의 `>=`와 `{}`가 각각 요구하는 동작을 찾습니다.

    ??? success "정답과 해설"
        비교는 가능합니다. `{}`로 출력하려면 `T: Display`도 필요합니다.

??? question "Q2. T: Ord + Display와 L: Display를 where로 어떻게 적나요?"
    `+`와 쉼표를 써 보세요.

    ??? success "정답과 해설"
        `where T: Ord + Display, L: Display`로 적습니다. `+`는 한 타입의 여러 조건을 잇고 쉼표는 타입별 조건을 구분합니다.

??? question "Q3. 출력식에서 T가 Display를 구현하지 않았다고 나오면 어디를 고칠까요?"
    정수로 호출했습니다.

    ??? success "정답과 해설"
        함수의 `T`에 `Display` 바운드를 추가합니다. 정수의 구현은 본문의 제네릭 계약을 대신할 수 없습니다.

??? question "Q4. 올바른 바운드를 선언했는데 Score 호출에서 E0277이 발생하는 이유는 무엇인가요?"
    `Score`에는 순서 비교에 필요한 트레이트만 파생돼 있습니다.

    ??? success "정답과 해설"
        `Score`에 `Display` 구현이 없습니다. `{}`에 넣을 표시 형식은 `impl Display for Score`에서 정합니다.

??? question "Q5. 두 String을 참조로 넘긴 뒤에도 다시 출력할 수 있나요?"
    비교 함수의 매개변수는 `&T`입니다.

    ??? success "정답과 해설"
        공유 참조로 빌렸으므로 호출 뒤에도 두 원본을 출력할 수 있습니다.

## 한 장 요약

- 비교와 출력은 각각 필요한 트레이트를 시그니처에 드러냅니다.
- 여러 타입의 계약은 `where`에 모으고 한 타입의 복수 조건은 `+`로 연결합니다.
- E0277에서 본문의 `T`와 호출 지점의 구체 타입을 구별하면 수정 위치가 보입니다.
- [06강 패턴 매칭](pattern-matching.md)에서 중첩된 값을 빌려 구조 분해하고 분기합니다.

## 더 읽기

- [The Rust Programming Language · 트레이트 바운드와 where](https://doc.rust-lang.org/book/ch10-02-traits.html)
- [Rust Reference · 트레이트와 라이프타임 바운드](https://doc.rust-lang.org/reference/trait-bounds.html)
- [표준 라이브러리 · Ord](https://doc.rust-lang.org/std/cmp/trait.Ord.html)
- [표준 라이브러리 · Display](https://doc.rust-lang.org/std/fmt/trait.Display.html)
- [Rust 오류 코드 · E0277](https://doc.rust-lang.org/error_codes/E0277.html)
