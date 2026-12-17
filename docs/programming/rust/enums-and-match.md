# 06. 열거형과 `match`

!!! abstract "이 강의의 핵심 한 줄"
    `enum`은 값이 될 수 있는 변형을 나열한 타입이고 변형마다 데이터를 담을 수 있다. `match`는 변형별로 갈래를 나누며, 가능한 모든 값이 어떤 갈래에 맞는지 컴파일러가 검사한다. 값이 있을 수도 없을 수도 있는 경우는 `Option<T>`의 `Some(값)`과 `None`으로 나타낸다.

예상 소요 40분 · 선행 지식 00~05강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- `enum`을 정의하고 데이터를 가진 변형을 만든다.
- `match`로 변형을 나누고 `E0004`(빠진 갈래)의 원인을 설명한다.
- `Option<T>`를 `match`와 `if let`으로 다룬다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
enum Light { Red, Yellow, Green }
fn name(light: &Light) -> &str {
    match light {
        Light::Red => "red",
        Light::Green => "green",
    }
}
```

컴파일될까요? 이론 2에서 확인하세요.

## 이론 1. 열거형과 변형

**열거형**(`enum`)은 값이 될 수 있는 **변형**을 나열해 정의하는 타입입니다. `Light`의 값은 `Red`, `Yellow`, `Green` 중 정확히 하나이고 `Light::Red`처럼 `타입::변형`으로 씁니다.

변형은 데이터를 가질 수 있습니다. 값이 없는 `Dot`, 값 하나를 가진 `Square(u32)`, 이름 붙은 필드를 가진 `Rect { width: u32, height: u32 }`가 한 열거형 안에 함께 있어도 되고, 만들 때는 `Shape::Square(3)`, `Shape::Rect { width: 2, height: 5 }`처럼 씁니다. 데이터의 모양이 달라도 모두 `Shape`의 값이라서 한 배열에 담을 수 있습니다. 구조체처럼 `impl`로 메서드를 붙입니다.

!!! warning "흔한 오해"
    `Shape::Square`가 `Shape`와 별개의 타입이라고 생각하기 쉽습니다. `Shape::Square(3)`의 타입은 `Shape`이고 변형은 타입이 아닙니다.

## 이론 2. match와 완전성

`match 값 { 패턴 => 식, ... }`은 위에서부터 패턴을 맞춰 보고 처음 맞는 갈래의 식을 실행합니다. `match`도 식이라서 값을 내고, 그래서 값을 내는 갈래들의 결과는 하나의 공통 타입으로 맞아야 합니다(대개 같은 타입이고, `&[1]`과 `&[2, 3]`을 `&[u8]`로 맞추듯 강제 변환으로 맞기도 합니다. 맞지 않으면 `E0308`이고 `panic!`으로 끝나는 갈래는 값을 내지 않습니다). 패턴에 변수를 쓰면 변형의 데이터를 꺼낼 수 있고(`Shape::Square(side)`), `&self`처럼 참조를 맞추면 꺼낸 변수는 데이터를 가리키는 참조입니다.

컴파일러는 가능한 모든 값이 어떤 갈래에 맞는지 검사하고(**완전성**), 빠진 값이 있으면 `E0004`입니다. 예측 문제는 `Yellow`가 빠져서 컴파일되지 않습니다. 해결은 변형을 모두 적거나 나머지를 한꺼번에 받는 갈래를 두는 것입니다. `_`는 값을 쓰지 않고 모두 받는 **와일드카드** 패턴이고, `other =>`처럼 이름만 쓰면 모두 받으면서 그 값을 `other`로 쓸 수 있습니다. 위에서부터 맞추므로 이런 갈래는 마지막에 두며, 뒤에 갈래가 더 있으면 도달할 수 없다는 경고가 납니다.

패턴 뒤에 `if 조건`을 붙인 **가드** 갈래는 조건이 참일 때만 선택되고, 완전성 검사에서는 값을 다 다루는 것으로 치지 않습니다. 그래서 값이 존재하는 타입(예: `i32`)에서 가드 갈래만 있는 `match`는 조건이 빈틈없어 보여도 `E0004`입니다. 정수는 범위 패턴(`0..=127`, `128..=255`)이 전체를 덮으면 가드 없이도 완전합니다.

```rust
--8<-- "examples/rust/enums-and-match/guards_only_match.rs"
```

!!! warning "흔한 오해"
    모든 경우를 다뤄야 하니 변형을 일일이 적어야 한다고 생각하기 쉽지만 `_` 갈래로 나머지를 받아도 됩니다. 다만 `_`를 쓰면 나중에 변형이 추가되어도 오류가 나지 않아서 새 변형의 처리가 빠졌는지 컴파일러가 알려 주지 못합니다.

## 이론 3. Option과 if let

값이 있을 수도 없을 수도 있는 경우를 나타내는 표준 열거형이 `Option<T>`입니다(`T`는 담을 값의 타입이고 `Option<i32>`는 "정수가 있을 수도 있음"으로 읽으면 됩니다). 변형은 값이 있는 `Some(값)`과 값이 없는 `None`이고, 미리 가져와 있어서 `Option::` 없이 씁니다. `None`은 `0`이나 빈 글자가 아니라 "값 없음"을 뜻하는 변형입니다. `Some(0)`은 값이 있고 그 값이 0인 경우입니다.

`Option<i32>`는 `i32`와 다른 타입이라 값을 바로 계산에 쓸 수 없습니다(`a + 1`은 `E0369`, `add_option_to_int.rs`). 꺼내려면 `match`로 `Some`과 `None`을 모두 다룹니다. 한 변형만 관심 있을 때는 짧게 `if let 패턴 = 식 { ... } else { ... }`을 쓰고, 맞지 않으면 `else`(생략 가능)를 실행합니다. `if let`은 나머지 변형을 검사하지 않으므로 완전성 오류가 나지 않습니다.

`unwrap()`은 `Some`이면 값을 꺼내고 `None`이면 실행 중 패닉합니다(`unwrap_none.rs`). 꺼내기 전에 `None`일 수 있다면 `match`나 `if let`을 씁니다.

!!! warning "흔한 오해"
    `Some(5)`가 `5`와 같은 값이라고 생각하기 쉽습니다. `Some(5)`는 `Option<i32>`이고 `5`는 `i32`라서 `match`나 `if let`으로 꺼내 써야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/enums-and-match/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/enums-and-match/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/enums-and-match/demo.expected"
```

확인할 것: `area`의 `match`는 세 변형을 모두 적어 `_`가 없습니다. `first_even`은 없으면 `None`을 돌려주고 호출한 쪽이 `match`와 `if let`으로 다룹니다. 마지막 `match`에서 `x if x < 0`은 가드이고 `_`가 나머지를 받습니다.

## 직접 해 보기

**신호등과 숫자**를 완성해 봅니다. 목표 출력은 `Red -> Green`, `숫자 7`, `숫자 아님`입니다. 맨 위의 `#![allow(unused)]`는 아직 쓰지 않는 값의 경고를 끕니다.

```rust
--8<-- "examples/rust/enums-and-match/practice_starter.rs"
```

1. `next`에서 `match self`로 `Red`는 `Green`, `Green`은 `Yellow`, `Yellow`는 `Red`를 돌려줍니다.
2. `describe`에서 `Some(n)`이면 `format!("숫자 {n}")`, `None`이면 `String::from("숫자 아님")`을 돌려줍니다.
3. 도전: `next`의 `match`에서 `Yellow` 갈래를 지우면 어떤 오류일까요? 그 자리에 `_` 갈래를 두면요?

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/enums-and-match/practice_solution.rs"
    ```

    실행 결과입니다. `Yellow` 갈래만 지우면 `E0004`이고, `_` 갈래를 두면 나머지를 받아 컴파일됩니다(`is_stop`).

    ```text
    --8<-- "examples/rust/enums-and-match/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 05강 복습: `#[derive(Debug)] struct P { x: u32 }`일 때 `P { x: 1 }`을 `{:?}`와 `{:#?}`로 출력하면 각각 어떻게 나올까요?"
    ??? success "정답과 해설"
        `{:?}`는 `P { x: 1 }` 한 줄이고, `{:#?}`는 `P {`, 들여쓴 `x: 1,`, `}`의 세 줄입니다.

??? question "Q2. `i32` 값에 `x if x > 0 => ...`와 `x if x <= 0 => ...` 두 갈래만 있는 `match`는?"
    A) 컴파일된다  B) `E0004`  C) `E0308`  D) 실행 중 패닉

    ??? success "정답과 해설"
        **B**. 가드 갈래는 완전성 계산에 들어가지 않아서, 값이 존재하는 `i32`에서는 `E0004`입니다. `_` 갈래를 더하면 컴파일됩니다.

??? question "Q3. `Shape::Rect { width: 2, height: 5 }`의 `area` 값은? (`Rect`는 `width * height`)"
    A) 7  B) 10  C) 25  D) 0

    ??? success "정답과 해설"
        **B**. `Shape::Rect { width, height }` 패턴으로 데이터를 꺼내 곱한 `10`입니다.

??? question "Q4. `let a: Option<i32> = Some(1); let b = a + 1;`의 결과는?"
    ??? success "정답과 해설"
        `E0369`입니다. `Option<i32>`는 `i32`와 다른 타입이라 `match`나 `if let`으로 꺼낸 뒤 계산합니다.

??? question "Q5. `first_even(&[1, 3, 5])`가 `None`을 돌려줄 때 그 결과에 `.unwrap()`을 부르면?"
    ??? success "정답과 해설"
        실행 중 패닉합니다(종료 코드 101). `None`에서는 꺼낼 값이 없어서입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `enum`의 값은 변형 중 하나이고 변형은 데이터를 가질 수 있다. 변형은 타입이 아니다.
    2. `match`는 위에서부터 맞추고 값을 내므로, 값을 내는 갈래의 결과는 공통 타입으로 맞아야 한다(아니면 `E0308`).
    3. 가능한 모든 값이 갈래에 맞아야 하고 빠지면 `E0004`다. `_`와 `other`가 나머지를 받는다.
    4. 가드가 붙은 갈래는 완전성 계산에 넣지 않는다(그래서 `i32`는 가드만으로는 `E0004`).
    5. `Option<T>`는 `Some(값)` 또는 `None`이고 `match`나 `if let`으로 꺼내며, `None`에 `unwrap()`하면 패닉한다.

!!! failure "가장 흔한 실수 3가지"
    - 변형을 하나 빠뜨린다(`E0004`).
    - `Option<i32>`를 `i32`처럼 계산에 쓴다(`E0369`).
    - `None`일 수 있는 값에 `unwrap()`을 부른다.

다음 강의: **07. 컬렉션과 문자열**

## 더 읽기

- [The Rust Programming Language: 열거형 정의하기](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html)
- [The Rust Programming Language: match 제어 흐름](https://doc.rust-lang.org/book/ch06-02-match.html)
- [The Rust Programming Language: if let](https://doc.rust-lang.org/book/ch06-03-if-let.html)
