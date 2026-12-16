# 02. 함수와 제어 흐름

!!! abstract "이 강의의 핵심 한 줄"
    함수는 마지막 식의 값을 돌려주고 블록·`if`도 값을 내는 식이다. 식은 값을 내고 문은 내지 않으므로 식 끝에 세미콜론을 붙이면 그 값은 버려진다. 반복은 횟수를 알면 `for`, 조건으로만 알면 `while`, 값을 들고 빠져나올 때는 `loop`를 쓴다.

예상 소요 35분 · 선행 지식 00~01강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- 매개변수와 반환 타입을 적어 함수를 정의하고, 호출 결과를 예측한다.
- 식과 문을 구분해 세미콜론이 값에 주는 영향을 설명한다.
- `if`, `loop`, `while`, `for`와 범위(`..`, `..=`)의 실행 횟수와 결과를 예측한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
fn add_one(n: i32) -> i32 {
    n + 1;
}
```

이 함수는 컴파일될까요? 이론 1에서 확인하세요.

## 이론 1. 함수와 반환값

함수는 `fn 이름(매개변수: 타입) -> 반환 타입 { 본문 }`으로 정의하고 `이름(값)`으로 호출합니다. 매개변수의 타입은 반드시 적어야 하며 컴파일러가 대신 정해 주지 않습니다. `main`도 함수이고, 함수의 정의가 호출보다 앞에 있지 않아도 됩니다. 반환 타입을 생략하면 `()`(유닛, "돌려줄 값이 없다"는 뜻의 값)을 돌려줍니다.

함수가 돌려주는 값은 **본문 마지막의 식**입니다. `n * n`처럼 세미콜론 없이 끝내면 그 값이 반환됩니다. `return 값;`은 함수를 중간에 끝낼 때 씁니다. 그런데 예측 문제처럼 `return` 없이 마지막 식에 세미콜론을 붙이면 값이 사라져 `()`를 돌려주게 되고, 반환 타입 `i32`와 맞지 않아 컴파일되지 않습니다. `return 값;`은 `;`가 있어도 값을 돌려줍니다.

```rust
--8<-- "examples/rust/functions-and-control-flow/semicolon_return.rs"
```

```text
error[E0308]: mismatched types
```

!!! warning "흔한 오해"
    값을 돌려주려면 반드시 `return`을 써야 한다고 생각하기 쉽습니다. Rust에서는 마지막 식이 곧 반환값이고 `return`은 일찍 끝낼 때 씁니다. 반대로 `return` 없이 마지막 식에 `;`를 붙이면 값이 사라져 `E0308`이 납니다.

## 이론 2. 식과 문, if

**문**은 동작을 하지만 값을 내지 않고(`let x = 3;`), **식**은 값으로 계산됩니다(`3 + 4`, `square(5)`). 식 뒤에 `;`를 붙이면 값을 버리는 문이 됩니다. 블록 `{ ... }`도 식이어서 마지막 식이 블록의 값이 됩니다. `let block = { let x = 3; x + 1 };`에서 `block`은 `4`이고, 마지막에 `;`를 붙이면 블록의 값은 `()`입니다.

`if`도 식이라 값을 낼 수 있습니다. `let label = if 조건 { "짝수" } else { "홀수" };`처럼 쓰며, 두 갈래의 결과는 호환되는 타입이어야 합니다(`1`과 `2.5`처럼 맞지 않으면 `E0308`이고, `&String`과 `&str`처럼 자동으로 맞춰지는 경우는 됩니다). `else`가 없으면 `if`의 값은 `()`라서 `println!`만 하는 `if`는 괜찮지만, `()`가 아닌 값이 필요한 자리에 쓰면 `E0317`입니다. 여러 갈래는 `else if`로 잇습니다. 조건 식은 `bool`이어야 합니다.

```rust
--8<-- "examples/rust/functions-and-control-flow/condition_not_bool.rs"
```

```text
error[E0308]: mismatched types
  expected `bool`, found integer
```

!!! warning "흔한 오해"
    `if n {`처럼 숫자가 0이 아니면 참으로 취급될 것 같지만, 조건은 `bool`이어야 합니다. `if n != 0 {`처럼 비교로 `bool`을 만들어야 합니다.

## 이론 3. 반복: loop, while, for

`loop`는 끝없이 반복하고 `break`로 빠져나옵니다. `break 값;`으로 값을 내보내면 `loop` 식의 값이 됩니다. 세 반복문 중 값을 내보낼 수 있는 것은 `loop`뿐이고, `while`·`for`에서 `break 값;`은 `E0571`입니다. `while 조건 { }`은 조건이 참인 동안 반복하며, 처음부터 거짓이면 한 번도 반복하지 않습니다. 조건이 참이어도 본문의 `break`나 `return`을 만나면 반복(또는 함수)이 끝납니다. 조건이 계속 참이고 본문에서 벗어나는 길이 없을 때만 끝없이 반복합니다.

`for 이름 in 범위 { }`는 범위의 값을 하나씩 꺼냅니다. `1..5`는 `1, 2, 3, 4`로 끝을 **포함하지 않고**, `1..=5`는 `5`까지 포함합니다. 거꾸로는 `(1..=3).rev()`, 건너뛰며는 `(0..10).step_by(4)`(`0, 4, 8`)이고, `3..3`처럼 비어 있으면 한 번도 돌지 않습니다. `break`는 가장 가까운 반복 전체를, `continue`는 이번 차례의 나머지만 끝냅니다.

고르는 기준은 이렇습니다. 횟수나 범위를 알면 `for`, 조건으로만 끝을 알 수 있으면 `while`, 값을 들고 빠져나와야 하면 `loop`입니다. `for`는 직접 올리는 변수가 없어 끝나지 않는 실수가 적습니다.

!!! warning "흔한 오해"
    `1..5`가 `5`를 포함한다고 생각하기 쉽습니다. 끝이 포함되지 않아 1부터 n까지는 `1..=n`이고, `0..n`은 n이 0 이상이면 정확히 n번 돕니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/functions-and-control-flow/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/functions-and-control-flow/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/functions-and-control-flow/demo.expected"
```

확인할 것: `square(5)`는 마지막 식 `n * n`이 반환되어 `25`이고, `block`은 `4`입니다. `is_even(7)`은 `return`에 닿지 못하고 마지막 `false`를 돌려줍니다. `loop`는 `n`이 100에서 50, 25, 12, 6, 3으로 5번 반으로 줄어 5 미만이 되는 때 `break steps`로 `5`를 내보냅니다. `print!`는 줄을 바꾸지 않는 출력입니다. `(1..=6).rev()`는 `6`부터 `1`까지이고 홀수는 `continue`로 건너뛰어 `6 4 2`에 `끝`이 이어집니다.

## 직접 해 보기

**배수의 합**을 완성해 봅니다. 목표 출력은 `1~10 중 3의 배수의 합: 18`입니다. 뼈대 맨 위의 `#![allow(unused)]`는 아직 쓰지 않은 값의 경고를 끄는 줄입니다.

```rust
--8<-- "examples/rust/functions-and-control-flow/practice_starter.rs"
```

1. `for i in 1..=limit`로 돌며 `i % k == 0`일 때만 `total`에 `i`를 더합니다.
2. 1부터 20까지 5의 배수의 합을 같은 함수로 구해 출력합니다.
3. 도전: `while`로 같은 함수를 만들어 봅니다. 반복 변수를 `1`씩 직접 올려야 합니다.

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/functions-and-control-flow/practice_solution.rs"
    ```

    실행 결과입니다. 이 답안의 `while`에서 `i += 1`을 빼면 `i`가 늘지 않아 끝나지 않습니다.

    ```text
    --8<-- "examples/rust/functions-and-control-flow/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 01강 복습: `mut` 없이 만든 변수에 다시 대입하면 나오는 오류 코드는?"
    ??? success "정답과 해설"
        `E0384`(`cannot assign twice to immutable variable`)입니다. 바꾸려면 `let mut`로 선언합니다.

??? question "Q2. `fn double(n: i32) -> i32 { n * 2; }`가 컴파일되지 않는 이유와 고치는 법은?"
    ??? success "정답과 해설"
        끝의 `;` 때문에 본문의 값이 `()`가 되어 반환 타입 `i32`와 맞지 않습니다(`E0308`). `;`를 지우면 `n * 2`가 반환됩니다.

??? question "Q3. `continue`가 있는 아래 반복이 끝난 뒤 출력되는 값은?"
    ```rust
    let mut odd_sum = 0;
    for i in 1..=5 {
        if i % 2 == 0 { continue; }
        odd_sum += i;
    }
    println!("{odd_sum}");
    ```

    ??? success "정답과 해설"
        **9**. 짝수일 때만 `continue`로 이번 차례를 건너뛰어 1 + 3 + 5입니다. `break`였다면 `i`가 2일 때 반복 전체가 끝나 `1`이 되었을 것입니다.

??? question "Q4. `break 값;`으로 값을 내보낼 수 있는 반복문은?"
    A) `loop`만  B) `loop`와 `while`  C) `loop`와 `for`  D) 셋 모두

    ??? success "정답과 해설"
        **A**. `loop`만 값을 낼 수 있고 `while`·`for`에서 `break 값;`은 `E0571`입니다.

??? question "Q5. `1..4`와 `1..=4`는 각각 어떤 값을 만들까요?"
    ??? success "정답과 해설"
        `1..4`는 `1, 2, 3`, `1..=4`는 `1, 2, 3, 4`입니다. `..`는 끝을 포함하지 않고 `..=`는 포함합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 함수는 `fn 이름(매개변수: 타입) -> 반환 타입`이고 매개변수 타입은 항상 적는다.
    2. 함수의 값은 본문 마지막의 식이며, `return` 없이 끝에 `;`를 붙이면 값이 `()`로 바뀐다.
    3. 블록과 `if`도 식이고, `if`의 두 갈래는 호환되는 타입이어야 하며(`else`가 없으면 값은 `()`) 조건 식은 `bool`이어야 한다.
    4. `loop`는 `break 값;`으로 값을 내고, `while`은 조건이 참인 동안 돌되 `break`·`return`으로도 끝난다.
    5. `for`의 범위 `a..b`는 끝을 포함하지 않고 `a..=b`는 포함한다.

!!! failure "가장 흔한 실수 3가지"
    - `return` 없이 반환할 식 끝에 `;`를 붙인다(`E0308`).
    - 조건에 숫자를 쓴다(`E0308`).
    - `while`의 조건이 계속 참이고 본문에 `break`·`return` 같은 탈출 경로도 없어 끝나지 않는다.

다음 강의: **03. 소유권과 이동**

## 더 읽기

- [The Rust Programming Language: 함수](https://doc.rust-lang.org/book/ch03-03-how-functions-work.html)
- [The Rust Programming Language: 제어 흐름](https://doc.rust-lang.org/book/ch03-05-control-flow.html)
