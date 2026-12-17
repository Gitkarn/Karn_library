# 08. 오류 처리와 `Result`

!!! abstract "이 강의의 핵심 한 줄"
    호출한 쪽이 대처할 수 있는 실패는 `Result<T, E>`로 돌려주고 `match`나 `?`로 처리한다. `unwrap`·`expect`는 `Err`(`Option`은 `None`)에서 패닉한다. 이 강의에서 `?`는 `Result`를 돌려주는 함수 안의 `Result`에, `Option`을 돌려주는 함수 안의 `Option`에 쓴다.

예상 소요 40분 · 선행 지식 00~07강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- 실패하는 상황을 보고 `panic!`과 `Result` 중 알맞은 쪽을 고른다.
- `Result`를 `match`로 처리하고 `unwrap`·`expect`가 패닉하는 조건을 설명한다.
- `?`를 쓸 수 있는 함수의 조건을 말하고 `parse`와 함께 쓴다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
fn main() {
    let n: i32 = "12a".parse().unwrap();
    println!("{n}");
}
```

컴파일되고 실행하면 무엇이 일어날까요? 이론 2에서 확인하세요.

## 이론 1. 패닉과 Result 중 고르기

**패닉**은 실행을 그 자리에서 멈추는 실패입니다. 06·07강의 `None`에 `unwrap()`과 범위 밖 `v[i]`가 패닉이고 `panic!("메시지")`로 직접 일으킬 수도 있습니다. `main` 스레드에서 패닉하면 기본 설정에서는 stderr에 메시지를 쓰고 종료 코드 101로 끝납니다(`unwrap_err.rs`). **`Result`**는 실패를 함수가 돌려주는 값으로 알려서 호출한 쪽이 다음 행동을 고르게 합니다.

- 호출한 쪽이 실패를 예상하고 대처할 수 있다(숫자 칸에 글자를 입력, 열려는 파일이 없음) → `Result`.
- 일어나면 버그이거나 약속이 깨져 진행할 수 없다(항상 양수여야 하는 값이 음수) → `panic!`.
- 예제·프로토타입·테스트처럼 실패하면 멈춰도 되는 곳 → 간단히 `unwrap`·`expect`.

!!! warning "흔한 오해"
    패닉은 모두 `Result`로 바꿔야 한다고 생각하기 쉽습니다. 버그를 알리는 패닉은 정상적인 선택입니다. 문제는 복구할 수 있는 실패에 패닉을 쓰는 경우이고, 그러면 호출한 쪽이 보통 다른 길을 고를 수 없습니다.

## 이론 2. Result와 match

`Result<T, E>`는 06강의 `Option`처럼 미리 가져와 있는 표준 열거형입니다. 변형은 성공한 값 `T`를 담는 `Ok(T)`와 실패한 이유 `E`를 담는 `Err(E)`입니다. `None`은 이유를 담지 않으므로 이유를 알려야 하면 `Result`를 씁니다.

`"42".parse::<i32>()`는 글자열을 정수로 바꾸려 시도해 `Result<i32, ParseIntError>`를 돌려줍니다. `"42"`는 `Ok(42)`이고 `"12a"`나 빈 글자열은 `Err(...)`입니다. 같은 `"300"`이 `i32`로는 `Ok`, `u8`(0~255)로는 `Err`입니다. 돌려받은 값은 06강처럼 `match`로 두 변형을 모두 다룹니다.

`unwrap()`은 `Ok`면 값을 꺼내고 `Err`면 패닉합니다(`E`가 `Debug`일 때 쓸 수 있습니다). `expect("메시지")`는 같은 조건에서 패닉 메시지에 내 문구를 넣습니다(`expect_err.rs`). 나머지 문구는 버전마다 다를 수 있으니 종료 코드 101과 내 문구만 믿으세요. 예측 문제는 `"12a"`가 `Err`라서 `unwrap`이 패닉합니다.

!!! warning "흔한 오해"
    `Err`가 나오면 프로그램이 멈춘다고 생각하기 쉽습니다. `Err`는 평범한 값이라 `match`로 처리하면 실행이 계속되고, 멈추는 것은 `unwrap`·`expect`가 `Err`를 만났을 때입니다.

## 이론 3. ? 연산자

`식?`는 `match`로 `Err(e) => return Err(e)`라고 쓰던 코드를 줄인 것입니다(오류 타입이 같을 때). 식이 `Ok(값)`이면 `식?`의 값은 그 값이고, `Err(e)`면 **그 자리에서 함수를 끝내며 `Err(e)`를 돌려줍니다**. 그래서 `?`는 그 값을 돌려줄 수 있는 함수 안에서만 쓰고, 이 강의의 경우는 둘입니다.

- 반환 타입이 `Result<_, E>`인 함수 안의 `Result`. 오류 타입이 `E`와 다르면 변환이 필요하고 중급에서 다루므로, 이 강의에서는 `E`를 `parse::<i32>()`가 주는 `ParseIntError`와 같게 둡니다.
- 반환 타입이 `Option<_>`인 함수 안의 `Option`. `None`이면 `None`을 돌려주고 끝납니다.

둘을 섞으면(`Result`를 돌려주는 함수에서 `Option`에 `?`, 또는 그 반대) `E0277`입니다(`mixed_question.rs`). 반환 타입이 `()`인 함수에서도 `E0277`입니다(`question_in_unit_fn.rs`). 섞어야 하면 `.ok_or(오류값)?`(`Option`을 `Result`로), `.ok()?`(`Result`를 `Option`으로)로 바꿉니다.

`main`의 반환 타입이 `Result<(), E>`면(`E`는 `Debug`) `main` 안에서도 `?`를 쓸 수 있습니다. `Err`로 끝나면 stderr에 `Error: `와 오류의 `Debug` 출력을 쓰고 종료 코드 1로 끝나며(`main_err.rs`, 확인한 환경은 Linux), `Ok(())`면 0입니다.

!!! warning "흔한 오해"
    `?`가 오류를 처리해 준다고 생각하기 쉽습니다. `?`는 오류를 호출한 쪽에 넘길 뿐이라서, 어디서도 처리하지 않으면 `Result`를 돌려주는 `main`에서 프로그램이 `Err`로 끝납니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/error-handling-with-result/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/error-handling-with-result/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/error-handling-with-result/demo.expected"
```

확인할 것: `half`는 `Result`를 돌려주므로 `parse`에 `?`를 쓰고, `first_initial`은 `Option`을 돌려주므로 `words.first()`에 `?`를 씁니다. `trim()`이 앞뒤 공백을 지워 `" 7 "`은 성공합니다. `match`가 두 변형을 다루므로 `"x1"`이 `Err`여도 실행은 계속됩니다. 마지막 `expect`는 틀릴 수 없는 고정된 글자라서 썼습니다.

## 직접 해 보기

**두 글자열 더하기**를 완성해 봅니다. 목표 출력은 `합 42`와 `정수가 아님`입니다. 입력은 둘 다 `i32`로 바꿀 수 있고 합도 `i32` 범위 안이라고 가정합니다(합이 범위를 넘으면 기본 빌드에서 덧셈이 패닉하고 `Err`가 아닙니다). 맨 위의 `#![allow(unused)]`는 아직 쓰지 않는 값의 경고를 끕니다.

```rust
--8<-- "examples/rust/error-handling-with-result/practice_starter.rs"
```

1. `add_texts`에서 `a`와 `b`를 `parse::<i32>()`하되 `?`로 실패를 넘기고, 합을 `Ok`로 돌려줍니다.
2. `describe`에서 `add_texts(a, b)`를 `match`로 나눠 `Ok(n)`이면 `format!("합 {n}")`, `Err(_)`이면 `String::from("정수가 아님")`을 돌려줍니다.
3. 도전: `main` 안에서 `add_texts("1", "2")?;`를 쓰면 어떤 오류일까요? 왜일까요?

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/error-handling-with-result/practice_solution.rs"
    ```

    실행 결과입니다. 도전은 `E0277`이고 `main`의 반환 타입이 `()`라서 오류를 돌려줄 수 없기 때문입니다.

    ```text
    --8<-- "examples/rust/error-handling-with-result/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 07강 복습: `let v = vec![1, 2, 3];`일 때 `v.get(5)`와 `v[5]`는 각각 어떻게 될까요?"
    ??? success "정답과 해설"
        `v.get(5)`는 `None`이고 `v[5]`는 범위 밖이라 패닉합니다.

??? question "Q2. `"abc".parse::<i32>()`의 결과는?"
    A) `Ok(0)`  B) `Err(...)`  C) 패닉  D) 컴파일 오류

    ??? success "정답과 해설"
        **B**. `Err(ParseIntError)`를 값으로 돌려줍니다. 뒤에 `unwrap()`을 부르면 그때 패닉합니다.

??? question "Q3. `fn main() { let n = "5".parse::<i32>()?; }`는 컴파일될까요?"
    ??? success "정답과 해설"
        `E0277`입니다. `main`의 반환 타입이 `()`라서 `Err`를 돌려줄 수 없습니다. `Result<(), std::num::ParseIntError>`로 바꾸고 끝에 `Ok(())`를 두면 컴파일됩니다(`n`을 쓰지 않으면 경고).

??? question "Q4. 다음 중 `Result`로 돌려주는 편이 알맞은 것은?"
    A) 사용자가 입력한 글자가 숫자가 아님  B) 항상 양수여야 하는 값이 음수로 들어옴(호출한 코드의 버그)

    ??? success "정답과 해설"
        **A**. 호출한 쪽이 예상하고 대처할 수 있는 실패입니다. B는 버그라서 `panic!`이 알맞을 수 있습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 호출한 쪽이 대처할 수 있는 실패는 `Result`, 버그는 `panic!`이 알맞다. 예제와 테스트에서는 `unwrap`·`expect`도 쓴다.
    2. `Result<T, E>`는 `Ok(T)` 또는 `Err(E)`이고 `match`로 둘 다 다룬다. `Err`는 평범한 값이다.
    3. `unwrap`·`expect`는 `Err`(`Option`은 `None`)에서 패닉한다(`main`에서는 종료 코드 101). `expect`는 내 문구를 메시지에 넣는다.
    4. `?`는 `Err`(`None`)면 그 자리에서 함수를 끝내며 돌려준다. `Result` 함수엔 `Result`에, `Option` 함수엔 `Option`에 쓰고 섞으면 `E0277`이다.
    5. `main`이 `Result<(), E>`를 돌려주면 `?`를 쓸 수 있고, `Err`로 끝나면 종료 코드 1이다.

!!! failure "가장 흔한 실수 3가지"
    - 반환 타입이 `()`인 함수에서 `?`를 쓴다(`E0277`).
    - 실패할 수 있는 입력에 `unwrap()`을 부른다.
    - `Result`를 받지 않고 문장으로만 쓴다(`unused_must_use` 경고, `-D warnings`에서는 오류, `ignored_result.rs`).

다음 강의: **09. 모듈, 패키지, `cargo test`**

## 더 읽기

- [The Rust Programming Language: 패닉](https://doc.rust-lang.org/book/ch09-01-unrecoverable-errors-with-panic.html)
- [The Rust Programming Language: Result](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)
- [The Rust Programming Language: panic!을 쓸지 말지](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html)
