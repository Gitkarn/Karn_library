# 01. 값, 변수, 타입

!!! abstract "이 강의의 핵심 한 줄"
    `let`으로 만든 변수는 기본적으로 바꿀 수 없고 바꾸려면 `mut`를 붙인다. 모든 값에는 컴파일할 때 정해지는 타입이 있으며, 정수는 타입마다 담을 수 있는 범위가 있어, 실행 중 덧셈이 범위를 넘으면(오버플로) 설정에 따라 패닉하거나 돌아간다.

예상 소요 35분 · 선행 지식 00강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- `let`, `mut`, 섀도잉을 구분해 코드의 결과를 예측한다.
- 정수·실수·불리언·문자 타입을 고르고 `as` 변환의 결과를 예측한다.
- 정수 덧셈 오버플로가 디버그와 릴리스에서 어떻게 다른지, 안전하게 다루는 메서드를 설명한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
let x = 5;
x = 6;
println!("{x}");
```

6이 출력될까요, 오류가 날까요? 이론 1에서 확인하세요.

## 이론 1. 변수, mut, 섀도잉

`let 이름 = 값;`은 값에 이름을 묶습니다. Rust의 변수는 기본적으로 **바꿀 수 없습니다**. 예측 문제처럼 한 번 묶은 이름에 다시 대입하면 컴파일이 실패합니다.

```rust
--8<-- "examples/rust/variables-and-types/immutable_assign.rs"
```

```text
error[E0384]: cannot assign twice to immutable variable `count`
```

메시지의 나머지는 버전마다 다르니 코드(`E0384`)와 핵심 문구만 기억하세요. 바꾸려는 변수는 `let mut count = 1;`로 선언합니다. 값이 바뀌는 곳을 `mut`로 찾을 수 있고, 실수로 바꾸면 컴파일러가 알려 줍니다.

같은 이름으로 `let`을 다시 쓰는 것을 **섀도잉**이라 합니다. 이름이 같은 **새 변수**가 만들어져 앞의 변수를 가립니다. 새 변수라서 `let spaces = spaces.len();`처럼 타입을 바꿀 수 있습니다. 블록(`{ }`) 안에서 섀도잉하면 블록이 끝날 때 새 변수가 사라지고 바깥 변수가 다시 보입니다. 상수는 `const MAX_LEVEL: u8 = 100;`처럼 타입을 반드시 적고 컴파일할 때 값이 정해져야 하며, `let`과 다릅니다.

!!! warning "흔한 오해"
    섀도잉을 값 변경으로 착각하기 쉽습니다. `mut` 변수는 같은 변수의 값을 바꾸며 타입은 바꾸지 못합니다(`let mut s = "abc"; s = s.len();`은 `E0308`). 섀도잉은 새 변수를 만드는 일이라 타입이 달라져도 되고, 블록이 끝나면 사라집니다.

## 이론 2. 스칼라 타입

값 하나를 나타내는 **스칼라 타입**은 정수, 실수, 불리언, 문자입니다. 이름의 숫자는 비트 수이고 정수 `i`는 부호가 있고 `u`는 없습니다. `n`비트 정수의 범위는 `u`가 `0`부터 `2^n - 1`, `i`가 `-2^(n-1)`부터 `2^(n-1) - 1`이라 `u8`은 0~255, `i8`은 -128~127입니다.

| 종류 | 타입 | 예 |
|---|---|---|
| 부호 있는 정수 | `i8` `i16` `i32` `i64` `i128` `isize` | `-5` |
| 부호 없는 정수 | `u8` `u16` `u32` `u64` `u128` `usize` | `255` |
| 실수 | `f32` `f64` | `3.14` |
| 불리언 | `bool` | `true` |
| 문자 | `char` | `'A'`, `'한'` |

`usize`는 컴퓨터의 주소 크기를 따르고 길이와 위치를 셀 때 씁니다(04강). 타입을 적지 않으면 컴파일러가 정합니다. 정수는 `i32`, 소수는 `f64`가 기본이고, `let level: u8 = 250;`이나 `250u8`처럼 직접 지정할 수 있습니다. `char`는 작은따옴표 한 글자이고 4바이트입니다.

정수끼리의 나눗셈은 0 쪽으로 버려 `7 / 2`는 `3`, `-7 / 2`는 `-3`이고, `%`의 부호는 왼쪽 값을 따라 `-7 % 3`은 `-1`입니다.

!!! warning "흔한 오해"
    `5`와 `5.0`은 다른 타입이라 `1 + 2.5`는 `E0277`(`cannot add a float to an integer`)로 컴파일되지 않습니다. `i32`와 `i64`도 섞어 더할 수 없으니 타입을 맞춰야 합니다.

## 이론 3. as 변환과 정수 오버플로

`값 as 타입`은 값을 다른 타입으로 바꿉니다. 더 좁은 정수로 바꾸면 아래 비트만 남아 `300_i32 as u8`은 `44`(300 - 256)입니다. 실수를 정수로 바꾸면 소수를 0 쪽으로 버려 `3.99 as i32`는 `3`, `-3.99 as i32`는 `-3`이고, 범위를 넘으면 가장 가까운 끝 값이 됩니다.

**오버플로**는 계산 결과가 타입의 범위를 넘는 일입니다. 값이 실행할 때 정해지는 덧셈(예: 함수 인자)은 `cargo run`처럼 기본(디버그) 빌드에서 **패닉**으로 프로그램을 멈추고 종료 코드 101을 냅니다. `--release` 빌드는 이 덧셈의 검사를 생략하고 범위의 반대편으로 돕니다. 아래 `next_level(255)`는 디버그에서 패닉, `--release`에서 `0`입니다(첫 줄 모양은 버전마다 다름).

```rust
--8<-- "examples/rust/variables-and-types/overflow_panic.rs"
```

```text
thread 'main' panicked at examples/rust/variables-and-types/overflow_panic.rs:2:5:
attempt to add with overflow
```

이는 `overflow-checks` 설정의 기본값입니다. 반면 `let level: u8 = 255; level + 1`처럼 컴파일러가 아는 상수 계산은 어느 빌드든 `this arithmetic operation will overflow` 오류로 컴파일되지 않습니다. 그래서 아래 메서드로 의도를 적습니다.

| 메서드 | 오버플로할 때 |
|---|---|
| `wrapping_add` | 돌아간 값(`250u8`에 `10`이면 `4`) |
| `checked_add` | `None`, 맞으면 `Some(값)`(이후 강의에서 설명) |
| `saturating_add` | 끝 값에서 멈춘 값(`255`) |
| `overflowing_add` | `(돌아간 값, 넘쳤는지)` 쌍 |

!!! warning "흔한 오해"
    "디버그는 항상 패닉, 릴리스는 항상 조용히 돎"이라고 단정하기 쉽습니다. 상수 계산이면 컴파일 오류이고, 덧셈은 설정으로 바뀌며, 0으로 나누기와 `i8::MIN / -1`은 릴리스에서도 패닉입니다. 결과를 믿어야 하면 `checked_*`·`wrapping_*`로 의도를 적습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/variables-and-types/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/variables-and-types/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/variables-and-types/demo.expected"
```

확인할 것: `mut`가 있는 `total`만 `+=`로 바뀝니다. `spaces`는 섀도잉으로 글자 조각에서 숫자(`3`)가 됩니다. `{:?}`는 `Some(255)` 같은 값을 코드 모양으로 출력합니다. `7 / 2`는 `3`, `7.0 / 2.0`은 `3.5`입니다. `as`는 `300`을 `44`로, `3.99`를 `3`으로 바꿉니다.

## 직접 해 보기

**온도 변환기**를 완성해 봅니다. 목표 출력은 `100도 = 212.0도`입니다. `{fahrenheit:.1}`은 소수 한 자리까지 출력하라는 서식입니다.

```rust
--8<-- "examples/rust/variables-and-types/practice_starter.rs"
```

1. 화씨는 `섭씨 * 9.0 / 5.0 + 32.0`입니다. 정수 `9`는 안 되고 `9.0`을 써야 합니다.
2. `level.checked_add(10)`의 결과를 `{:?}`로 출력합니다. 250 + 10은 범위를 넘으므로 `None`이 나옵니다.
3. `fahrenheit as i32`로 섀도잉해 정수로 출력합니다.
4. 도전: `level`이 `245`라면 2번의 결과는?

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/variables-and-types/practice_solution.rs"
    ```

    실행 결과입니다. 245 + 10은 255라서 도전의 답은 `Some(255)`입니다.

    ```text
    --8<-- "examples/rust/variables-and-types/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 00강 복습: `cargo build`로 만든 실행 파일은 어느 폴더에 생길까요?"
    ??? success "정답과 해설"
        `target/debug/`입니다. `--release`를 붙이면 `target/release/`에 생깁니다.

??? question "Q2. 아래 코드가 출력하는 두 값은?"
    ```rust
    let x = 5;
    let x = x * 2;
    { let x = x + 1; println!("{x}"); }
    println!("{x}");
    ```

    ??? success "정답과 해설"
        **11**과 **10**. 블록 안의 `x`는 새 변수이고, 블록이 끝나면 사라져 바깥의 `x`(10)가 보입니다.

??? question "Q3. `a`가 `200u8`일 때 `a.wrapping_add(100)`, `a.checked_add(100)`, `a.saturating_add(100)`은?"
    A) `44`, `None`, `255`  B) `300`, `None`, `255`  C) `44`, `Some(44)`, `255`  D) 모두 패닉

    ??? success "정답과 해설"
        **A**. 합 300은 `u8` 범위(255)를 넘습니다. 돌아가면 300 - 256 = 44, `checked_add`는 `None`, `saturating_add`는 255입니다.

??? question "Q4. `next_level(255)`(`level + 1`을 돌려주는 `u8` 함수)는 디버그와 `--release` 빌드에서 각각 어떻게 될까요?"
    ??? success "정답과 해설"
        디버그는 `attempt to add with overflow` 패닉(종료 코드 101), `--release`는 `0`입니다. 값이 보이는 `255u8 + 1`은 둘 다 컴파일 오류입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 변수는 기본적으로 바꿀 수 없고, `let mut`로 선언한 변수만 값을 바꾼다.
    2. 섀도잉(`let`을 다시 씀)은 새 변수를 만들어 타입도 바꿀 수 있고 블록이 끝나면 사라진다.
    3. 정수는 `i32`, 소수는 `f64`가 기본이며 정수와 실수, `i32`와 `i64`는 섞어 더할 수 없다.
    4. `as`는 정수를 좁히면 아래 비트만 남기고 실수를 정수로 바꾸면 0 쪽으로 버린다.
    5. 실행 중 정해진 값의 덧셈 오버플로는 디버그에서 패닉, `--release`에서 돌아감이 기본이고 상수 계산은 컴파일 오류다. `checked_*`·`wrapping_*`·`saturating_*`로 의도를 적는다.

!!! failure "가장 흔한 실수 3가지"
    - `mut` 없이 변수에 다시 대입한다(`E0384`).
    - `1 + 2.5`처럼 정수와 실수를 섞는다(`E0277`).
    - 디버그에서만 시험해 릴리스 동작을 놓친다.

다음 강의: **02. 함수와 제어 흐름**

## 더 읽기

- [The Rust Programming Language: 변수와 가변성](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html)
- [The Rust Programming Language: 데이터 타입](https://doc.rust-lang.org/book/ch03-02-data-types.html)
