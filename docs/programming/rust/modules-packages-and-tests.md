# 09. 모듈, 패키지, `cargo test`

!!! abstract "이 강의의 핵심 한 줄"
    모듈 안의 함수와 모듈은 `pub`이 없으면 정의된 모듈과 그 자손에서만 쓸 수 있고 `use`는 이름을 줄일 뿐이다. 패키지는 `Cargo.toml`이 묶은 크레이트들이고, `#[test]` 함수는 테스트 빌드(`cargo test`)에서만 컴파일·실행된다.

예상 소요 45분 · 선행 지식 00~08강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- `mod`와 `pub`으로 코드를 나누고 비공개 항목에 닿는 범위를 설명한다.
- `use`와 경로(`crate`·`self`·`super`)를 읽고 패키지와 크레이트를 구분한다.
- `#[test]`와 `assert_eq!`로 테스트를 쓰고 `cargo test` 출력을 읽는다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
mod shop {
    fn tax(price: u32) -> u32 { price / 10 }
    pub fn total(price: u32) -> u32 { price + tax(price) }
}
fn main() { println!("{}", shop::tax(200)); }
```

컴파일될까요? 이론 1에서 확인하세요.

## 이론 1. 모듈과 공개 범위

**모듈**(`mod 이름 { ... }`)은 함수·구조체·열거형·다른 모듈을 한 이름 아래 묶고 `shop::total`처럼 `::`로 이은 경로로 부릅니다. 루트 파일(`src/main.rs` 등)의 맨 바깥도 모듈이고 `crate`로 가리킵니다.

모듈 안의 함수·구조체·모듈은 `pub`이 없으면 **비공개**이고, 선언된 모듈과 그 자손 모듈에서만 보입니다. 루트에 선언한 비공개 `mod shop`은 루트와 그 자손에서 보입니다. 경로는 쓰는 위치에서 풀리므로 루트에서는 `shop::total()`, 루트의 자손 모듈에서는 깊이와 관계없이 `crate::shop::total()`로 씁니다. 자손에서 이름을 가져오지 않고 `shop::total()`만 쓰면 `E0433`이고, `use crate::shop;`로 가져오면 쓸 수 있습니다. 예측 문제의 `tax`는 `shop`의 비공개 함수라서 부모인 루트의 `main`에서는 `E0603`입니다(`private_function.rs`). 같은 모듈의 `total`과 자손인 `coupon`·`tests`는 `tax`를 쓸 수 있습니다(`demo.rs`). `shop` 안에 비공개로 선언한 `mod inner`는 `shop` 밖에서 보이지 않아 그 안의 `pub fn`도 `E0603`입니다(`private_module.rs`).

!!! warning "흔한 오해"
    `pub mod`면 안의 함수도 공개된다고 생각하기 쉽습니다. 함수에 `pub`이 없으면 `pub mod` 안에서도 선언 모듈 밖에서는 `E0603`입니다.

## 이론 2. use, 경로, 패키지와 크레이트

`use 경로;`는 이름을 가져와 짧게 부르게 할 뿐 비공개 항목을 보이게 하지는 않습니다(`E0603`, `use_private.rs`). 경로는 `crate::`(크레이트 루트), `self::`(현재 모듈), `super::`(한 단계 위 부모 모듈)로 시작할 수 있습니다. 안쪽 모듈에서 다른 모듈을 쓰려면 `use crate::shop::total;`처럼 명시합니다. `use shop::total;`은 `shop`이 그 모듈 안에 없으면 `E0432`입니다(`use std::...`는 그대로 씁니다). `src/main.rs`가 커지면 `mod shop;`으로 선언하고 내용을 `src/shop.rs`(또는 `src/shop/mod.rs`)에 둘 수 있고 규칙은 같습니다.

**크레이트**는 컴파일러가 한 번에 컴파일하는 단위로, 루트 파일에서 시작하는 모듈 나무입니다. 실행 파일이 되는 **바이너리 크레이트**(`main`이 있음)와 다른 코드가 가져다 쓰는 **라이브러리 크레이트**가 있습니다(`rustc`로 컴파일한 파일 하나가 크레이트 하나). **패키지**는 `Cargo.toml`이 묶은 크레이트들로, 라이브러리는 최대 하나, 바이너리는 여러 개이고 크레이트가 하나는 있어야 합니다. 기본 루트 파일은 `src/main.rs`(바이너리)와 `src/lib.rs`(라이브러리)입니다.

!!! warning "흔한 오해"
    패키지와 크레이트는 다릅니다. `main.rs`와 `lib.rs`가 함께 있으면 크레이트가 둘입니다.

## 이론 3. 단위 테스트와 cargo test

`#[test]`를 붙인 인자·반환값 없는 함수는 테스트이고, `#[should_panic]`이 없으면 패닉 없이 끝날 때 통과, 패닉하면 실패입니다. `assert_eq!(왼쪽, 오른쪽)`은 두 값이 같으면 넘어가고 다르면 `left`·`right`로 보여 주며 패닉합니다(값에 `==`와 `{:?}`를 쓸 수 있어야 합니다).

`cargo test`(이 강의에서는 `rustc --test`)는 `#[test]` 함수를 모아 실행하는 **테스트 빌드**를 만들어 실행하고, 일반 빌드(`cargo run`, `rustc`)에는 `#[test]` 함수가 들어가지 않습니다. `#[cfg(test)]`는 "테스트 빌드일 때만 컴파일"하라는 조건이라 붙인 모듈은 일반 빌드에서 통째로 빠집니다(없으면 테스트용 `use`가 `unused` 경고). 단위 테스트는 테스트할 코드와 같은 모듈 안에 `#[cfg(test)] mod tests { use super::*; ... }`로 둡니다.

출력은 `running 3 tests`, 테스트마다 `test 경로 ... ok`(실패는 `FAILED`), 요약 `test result: ok. 3 passed; ...` 순입니다. 테스트는 기본적으로 병렬 실행이라 `test` 줄 순서가 실행마다 다를 수 있고 요약 끝에 시간이 붙습니다. 실패한 테스트의 패닉은 그 테스트만 `FAILED`로 만들고 나머지는 실행되며, 요약은 `FAILED. 1 passed; 1 failed`, 종료 코드는 101입니다(`failing_test.rs`). `cargo`는 크레이트마다 `Running unittests ...` 구간을 따로 내고, 라이브러리 크레이트가 있으면 `Doc-tests`가 이어집니다.

!!! warning "흔한 오해"
    `#[test]` 함수가 `cargo run`에서도 실행된다고 생각하기 쉽습니다. 테스트 빌드에서만 컴파일·실행됩니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/modules-packages-and-tests/demo.rs
./target/demo
rustc --edition 2024 --test --out-dir target --crate-name demo_test examples/rust/modules-packages-and-tests/demo.rs
./target/demo_test
```

```rust
--8<-- "examples/rust/modules-packages-and-tests/demo.rs"
```

첫 실행은 `220`과 `214`를 출력합니다. 테스트 빌드의 출력에는 CI가 확인하는 다음 줄이 있고, 순서와 시간은 다를 수 있습니다.

```text
--8<-- "examples/rust/modules-packages-and-tests/demo.test"
```

## 직접 해 보기

**온도 변환 모듈**을 완성해 봅니다. 목표 출력은 `212`와 `-40`이고 `--test` 빌드는 `2 passed`를 보여야 합니다. 맨 위의 `#![allow(unused)]`는 아직 쓰지 않는 값의 경고를 끕니다.

```rust
--8<-- "examples/rust/modules-packages-and-tests/practice_starter.rs"
```

1. `to_fahrenheit`에 `pub`을 붙이고 `main`의 주석을 풉니다.
2. `tests` 모듈에 `to_fahrenheit(0)`은 32, `to_fahrenheit(100)`은 212인 테스트를 씁니다.
3. 도전: `pub`을 빼면? 기대값을 틀리게 고치면 `--test` 출력은?

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/modules-packages-and-tests/practice_solution.rs"
    ```

    실행 결과입니다. `pub`을 빼면 `E0603`, 틀린 기대값은 그 테스트만 `FAILED`입니다.

    ```text
    --8<-- "examples/rust/modules-packages-and-tests/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 08강 복습: `Option<char>`를 돌려주는 `first_digit`가 `text.chars().next()?`로 첫 글자를 꺼낼 때 `first_digit("")`는?"
    ??? success "정답과 해설"
        `None`입니다. `next()`가 `None`이라 `?`가 `None`을 돌려주며 함수를 끝냅니다.

??? question "Q2. `mod a { fn f() {} pub fn g() {} mod b { pub fn h() {} } }`일 때 `mod a` 밖에 있는 `main`에서 컴파일되는 호출은?"
    A) `a::f()`  B) `a::g()`  C) `a::b::h()`  D) 셋 모두

    ??? success "정답과 해설"
        **B**. `f`는 `pub`이 아니고 `h`는 `pub`이어도 모듈 `b`가 `a` 안에서 비공개라서, `a` 밖의 `main`에서는 둘 다 `E0603`입니다.

??? question "Q3. 기본 배치로 `Cargo.toml` 하나와 `src/main.rs`, `src/lib.rs`가 있는 폴더에는 패키지와 크레이트가 각각 몇 개일까요?"
    ??? success "정답과 해설"
        패키지 1개, 크레이트 2개(바이너리와 라이브러리)입니다.

??? question "Q4. 요약이 `test result: FAILED. 2 passed; 1 failed; ...`일 때 맞는 설명은?"
    A) 실패 뒤의 테스트는 실행되지 않았다  B) 셋 다 실행되었고 하나가 실패해서 종료 코드가 0이 아니다  C) 실패가 프로그램을 중단시켰다

    ??? success "정답과 해설"
        **B**. 패닉은 그 테스트만 실패시키고 나머지는 실행됩니다. 하나라도 실패하면 종료 코드는 0이 아닙니다(101).

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 함수·모듈은 `pub`이 없으면 선언된 모듈과 그 자손에서만 보이고, 비공개라 접근할 수 없으면 `E0603`이다.
    2. `pub mod`여도 안의 함수는 각자 `pub`이 있어야 선언 모듈 밖에서 쓴다. `use`는 공개 범위를 바꾸지 않는다.
    3. 경로는 `crate::`, `self::`, `super::`로 시작할 수 있다. 안쪽 모듈에서 다른 모듈은 `crate::`로 쓴다.
    4. 크레이트는 컴파일 단위, 패키지는 `Cargo.toml`이 묶은 크레이트들이다.
    5. `#[test]`는 테스트 빌드에서만 실행된다. 줄 순서는 달라질 수 있고 실패한 테스트만 `FAILED`다.

!!! failure "가장 흔한 실수 3가지"
    - 밖에서 부를 함수·모듈에 `pub`을 빠뜨린다(`E0603`).
    - `use`로 비공개 항목을 가져오려 한다.
    - 테스트 출력의 줄 순서에 기대거나 `tests`의 `use super::*;`를 빠뜨린다.

[중급 준비 실습](../rust-intermediate/preparation.md)을 거쳐 [중급 01강](../rust-intermediate/ownership-and-partial-moves.md)으로 이어집니다.

## 더 읽기

- [The Rust Programming Language: 패키지와 크레이트](https://doc.rust-lang.org/book/ch07-01-packages-and-crates.html)
- [The Rust Programming Language: 테스트 작성하기](https://doc.rust-lang.org/book/ch11-01-writing-tests.html)
