# 05. 구조체와 메서드

!!! abstract "이 강의의 핵심 한 줄"
    `struct`는 필드(튜플 구조체는 이름 없이 번호로 읽음)를 묶어 새 타입을 만들고, `impl` 블록은 그 타입의 함수를 붙인다. 이 강의의 메서드는 첫 매개변수가 `&self`(읽기), `&mut self`(필드 수정), `self`(소비) 중 하나이고, 소비한 값은 `Copy`가 아니면 이후 쓸 수 없다.

예상 소요 40분 · 선행 지식 00~04강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- `struct`를 정의하고 필드를 읽고 고친다.
- `impl`로 메서드와 연관 함수를 만들고 `&self`, `&mut self`, `self`를 구분해 쓴다.
- `#[derive(Debug)]`와 `{:?}`로 구조체를 출력한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
struct Counter {
    count: u32,
}
impl Counter {
    fn bump(&self) {
        self.count += 1;
    }
}
```

컴파일될까요? 이론 2에서 확인하세요.

## 이론 1. 구조체

서로 다른 타입의 값을 이름을 붙여 하나로 묶으려면 **구조체**(`struct`)를 정의합니다(이름 없는 묶음은 이론 3). 구조체는 **필드**의 이름과 타입을 적은 설계도이고, 실제 값은 `Rectangle { width: 3, height: 4 }`처럼 모든 필드의 값을 직접 적어 만듭니다. 이렇게 만든 값을 **인스턴스**라 하고, 필드는 `r.width`로 읽습니다. 이 형태에서 필드를 하나라도 빠뜨리면 컴파일되지 않습니다(`E0063`).

값을 직접 담은 변수의 필드를 고치려면 그 변수가 `let mut`이어야 합니다. `mut`은 변수 단위라서 필드 하나만 `mut`로 만들 수는 없고, `mut`가 아닌 변수의 필드에 대입하면 `E0594`입니다.

```rust
--8<-- "examples/rust/structs-and-methods/immutable_binding_field.rs"
```

필드가 `String`이면 구조체가 그 값을 소유해서, 구조체를 넘기면 필드도 03강처럼 함께 이동합니다.

!!! warning "흔한 오해"
    필드마다 `mut`를 붙일 수 있다고 생각하기 쉽습니다. `mut`는 필드가 아니라 값을 직접 담은 변수에 붙고, `&mut` 참조로 받은 값은 참조를 통해 고칩니다.

## 이론 2. 메서드와 연관 함수

`impl 타입 { ... }` 블록 안에 쓴 함수를 그 타입의 **연관 함수**라 하고, 호출은 `Rectangle::new(3, 4)`처럼 `타입::이름`입니다. 첫 매개변수가 `self`인 연관 함수가 **메서드**이고(`self: Box<Self>` 같은 형태도 있지만 이 강의는 `self`, `&self`, `&mut self`를 다룹니다) `r.area()`처럼 값 뒤에 `.`을 붙여 부릅니다. `new`는 관례 이름일 뿐 문법이 아니고, 타입 안에서는 `Self`가 그 타입을 가리킵니다.

첫 매개변수 세 가지는 03·04강의 규칙과 같습니다. `&self`는 읽기 참조라서 필드를 읽기만 하고(지금까지 배운 필드 타입은 읽기 참조로 고칠 수 없습니다), `&mut self`는 변경 참조라서 필드를 고치며, `self`는 값 자체를 받아 소유권이 이동합니다. 점 호출은 컴파일러가 `&r`이나 `&mut r`을 알아서 만들어 넘기므로, 값을 직접 담은 `r`로 `r.widen(2)`를 부르려면 `let mut`이어야 합니다(아니면 `E0596`).

```rust
--8<-- "examples/rust/structs-and-methods/assign_through_shared_self.rs"
```

예측 문제는 `&self`로 필드를 고치려 해서 `E0594`이고, `&mut self`로 바꾸면 컴파일됩니다. `self`를 받는 메서드를 값을 직접 담은 변수로 부르면 그 값을 소비합니다. 값의 타입이 `Copy`가 아니면 호출 뒤에 쓸 수 없습니다(`E0382`, `use_after_self_consumed.rs`). 모든 필드가 `Copy`일 때 `#[derive(Clone, Copy)]`를 붙인 타입은 복사되어 호출 뒤에도 쓸 수 있습니다.

!!! warning "흔한 오해"
    `self`를 받는 메서드를 부르면 항상 값이 사라진다고 생각하기 쉽습니다. 사라지는 것은 그 타입이 `Copy`가 아닐 때입니다.

## 이론 3. derive(Debug)와 튜플 구조체

`println!("{r:?}")`의 `{:?}`는 디버깅용 출력이고 `Debug`를 구현한 타입에만 쓸 수 있습니다. 구조체 정의 위에 `#[derive(Debug)]`를 붙이면 컴파일러가 구현해 줍니다(이 강의의 `Rectangle`처럼 제네릭 매개변수가 없는 구조체는 필드 타입이 모두 `Debug`일 때). 구현하지 않은 타입에 `{:?}`를 쓰면 `E0277`입니다. 결과는 `Rectangle { width: 5, height: 4 }`처럼 타입 이름과 필드 이름·값이고, `{:#?}`는 같은 내용을 줄을 나눠 출력합니다.

필드에 이름 없이 타입만 적은 **튜플 구조체**도 있습니다. `struct Meters(f64);`로 정의하고 `Meters(2.5)`로 만들며 필드는 `.0`으로 읽습니다.

!!! warning "흔한 오해"
    `{:?}` 출력이 사용자에게 보여 줄 최종 형식이라고 생각하기 쉽습니다. 개발자가 값을 확인하는 용도입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/structs-and-methods/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/structs-and-methods/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/structs-and-methods/demo.expected"
```

확인할 것: `new`는 `Rectangle::new`로 부르고, `area`는 `&self`, `widen`은 `&mut self`입니다. `into_pair`가 `self`를 소비하므로 그 뒤에 `r`은 쓰지 않습니다.

## 직접 해 보기

**점수판**을 완성해 봅니다. 목표 출력은 `Ann: 0`과 `Ann: 12`입니다. 맨 위의 `#![allow(unused)]`는 아직 쓰지 않은 값의 경고를 꺼 두는 줄입니다.

```rust
--8<-- "examples/rust/structs-and-methods/practice_starter.rs"
```

1. `new`가 `&str`을 `String::from`으로 바꿔 담은 `Scoreboard`를 돌려줍니다.
2. `add`에서 `self.points`에 `extra`를 더합니다.
3. `summary`가 `format!("{}: {}", ...)`로 `Ann: 12` 같은 글자를 만듭니다(`format!`은 `println!`처럼 쓰되 출력하지 않고 `String`을 돌려줍니다).
4. 도전: `#[derive(Debug)]`를 붙여 `{board:?}`를 출력하고, `self`를 받아 `name`만 돌려주는 `into_name`을 만들어 호출 뒤에 `board`를 쓰면 어떤 오류일까요?

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/structs-and-methods/practice_solution.rs"
    ```

    실행 결과입니다. `into_name` 뒤에 `board`를 쓰면 `E0382`입니다(`self`를 소비했고 `Scoreboard`는 `Copy`가 아닙니다).

    ```text
    --8<-- "examples/rust/structs-and-methods/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 04강 복습: `let text = String::from("a");`(`mut` 없음) 뒤에 `add_bang(&mut text);`를 부르면 나오는 오류 코드는?"
    ??? success "정답과 해설"
        `E0596`입니다. 값을 직접 담은 변수에서 `&mut`를 만들려면 `let mut`이어야 하고, 그런 변수로 `&mut self` 메서드를 부를 때도 같습니다.

??? question "Q2. 호출한 변수에 값을 남긴 채 `u32` 필드를 고치는 메서드의 첫 매개변수로 알맞은 것은?"
    A) `self`  B) `&self`  C) `&mut self`  D) 매개변수 없음

    ??? success "정답과 해설"
        **C**. `&mut self`는 호출한 변수의 원래 필드를 바꿉니다. `&self`로 `u32` 필드에 대입하면 `E0594`입니다. `self`는 `Copy`가 아닌 값은 이동시키고 `Copy` 값은 복사본을 받으므로, 어느 쪽이든 원래 필드를 고치지 못합니다.

??? question "Q3. `Rectangle`이 `Copy`가 아니고 `r`이 값을 직접 담은 변수일 때 `let p = r.into_pair();`(`into_pair(self)`) 뒤에 `r.area()`를 부르면?"
    A) 컴파일된다  B) `E0382`  C) `E0594`  D) 실행 중 패닉

    ??? success "정답과 해설"
        **B**. `self`를 받는 메서드가 `r`을 이동시켰기 때문입니다. `Copy`를 구현한 타입이었다면 복사되어 컴파일됩니다.

??? question "Q4. `Counter::new()`와 `c.bump()` 중 메서드가 아닌 연관 함수는?"
    ??? success "정답과 해설"
        `Counter::new()`입니다. 첫 매개변수가 `self` 계열이 아니라서 `타입::이름`으로 부릅니다.

??? question "Q5. `Debug`를 구현하지 않은 구조체(`derive`도 없음)를 `{:?}`로 출력하면 나오는 오류 코드는?"
    ??? success "정답과 해설"
        `E0277`입니다. `Debug`가 구현되어 있지 않다는 뜻이고, `Rectangle`처럼 제네릭 매개변수가 없는 구조체는 필드 타입이 모두 `Debug`이면 `#[derive(Debug)]`로 구현할 수 있습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `struct`는 필드를 묶고(튜플 구조체는 `.0`처럼 번호로 읽는다), 이 강의의 인스턴스는 모든 필드의 값을 직접 적어 만든다.
    2. 값을 직접 담은 변수의 필드를 고치려면 그 변수가 `let mut`이어야 한다.
    3. `impl` 안의 함수는 연관 함수이고, 첫 매개변수가 `self` 계열이면 메서드다.
    4. 이 강의의 메서드는 `&self`(읽기), `&mut self`(필드 수정), `self`(소비)이고, 소비한 값은 `Copy`가 아니면 이후 쓸 수 없다.
    5. `{:?}`는 `Debug`를 구현한 타입에만 쓸 수 있고, 제네릭 매개변수가 없는 구조체는 필드 타입이 모두 `Debug`일 때 `#[derive(Debug)]`로 구현한다.

!!! failure "가장 흔한 실수 3가지"
    - `&self` 메서드 안에서 필드에 대입한다(`E0594`).
    - `self`를 받는 메서드를 부른 뒤 `Copy`가 아닌 값을 다시 쓴다(`E0382`).
    - `let mut` 없이 값을 직접 담은 변수로 `&mut self` 메서드를 부른다(`E0596`).

다음 강의: **06. 열거형과 `match`**

## 더 읽기

- [The Rust Programming Language: 구조체 정의와 인스턴스화](https://doc.rust-lang.org/book/ch05-01-defining-structs.html)
- [The Rust Programming Language: 메서드 문법](https://doc.rust-lang.org/book/ch05-03-method-syntax.html)
