# 11. 사용자 정의 오류

예상 소요 50분 · 선행 지식 [중급 준비 실습](preparation.md), [입문 08강 Result](../rust/error-handling-with-result.md), [06강 패턴 매칭](pattern-matching.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    주문 수량의 변환 실패와 검증 실패를 열거형으로 구분하고, 호출자에게 메시지와 원인을 전달합니다.

## 이번 강의의 목표

- 준비 실습의 `trim().parse::<u32>()` 다음에 주문 수량의 범위 규칙을 적용한다.
- `Display`로 메시지를 작성하고 `Error::source`로 원래 오류를 빌려 준다.
- `From<ParseIntError>`와 `?`를 연결하고 정상값, 양쪽 경계값, 두 실패 종류를 검사한다.

## 먼저 예측해 보기

주문 수량이 1 이상 100 이하라고 합시다. `" 42 "`, `"four"`, `"0"`, `"101"` 중 어느 입력이 정수 변환에서 실패하고 어느 입력이 주문 규칙 검사에서 실패할까요?

## 이론 1. 변환과 검증의 실패 구분하기

준비 실습에서는 공백을 제거하고 `u32`로 파싱한 결과를 그대로 돌려줬습니다. 이 강의에서는 같은 변환 뒤에 **1~100개**라는 주문 규칙을 추가합니다. 반환 타입은 `Result<u32, QuantityError>`입니다.

```rust
--8<-- "examples/rust-intermediate/custom-errors/demo.rs:enum"
```

`Parse`는 표준 파서가 반환한 `ParseIntError`를 보관합니다. `OutOfRange`는 변환에 성공한 수량을 보관합니다. 호출자는 이 두 경우를 `match`로 나눠 처리할 수 있습니다.

!!! warning "흔한 오해"
    `"0"`과 `"101"`은 모두 `u32` 값으로 변환됩니다. 주문 규칙에서 거절됩니다. `"4294967296"`은 `u32`의 최댓값을 넘어 변환 단계에서 실패합니다.

## 이론 2. 메시지와 원인 연결하기

`Error`는 `Debug`와 `Display`를 요구합니다. 이 예제는 `#[derive(Debug)]`로 디버그 표현을 만들고 `Display`를 직접 구현해 `{error}`로 표시할 메시지를 정합니다.

```rust
--8<-- "examples/rust-intermediate/custom-errors/demo.rs:traits"
```

`Error::source`는 변환 실패일 때 내부 오류의 참조를 `Some`으로 돌려줍니다. 범위 오류는 이 함수에서 직접 만들어 감싼 원인이 없으므로 `None`입니다. 반환 타입의 `dyn Error`는 원인의 구체 타입을 감추며, 반환 참조는 `&self`를 빌린 기간에만 사용할 수 있습니다.

!!! warning "흔한 오해"
    `println!("{error}")`는 `Display`로 정한 한 줄을 출력합니다. 원인까지 보고하려면 호출자가 `source()`를 조회해야 합니다.

## 이론 3. From과 물음표 연산자

```rust
--8<-- "examples/rust-intermediate/custom-errors/demo.rs:parse"
```

`Result`에 붙인 `?`는 `Ok(value)`에서 값을 꺼냅니다. `Err(cause)`에서는 `QuantityError::from(cause)`로 원인을 감싸고 즉시 `Err`를 반환합니다. 따라서 범위 검사는 변환이 성공한 뒤 실행됩니다.

!!! warning "흔한 오해"
    열거형에 `Parse(ParseIntError)`를 선언해도 변환 구현이 생기지 않습니다. 여러 위치에 같은 변환을 적용하려면 `From`을, 특정 호출에만 변환을 지정하려면 아래 예제처럼 `map_err`를 쓸 수 있습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/custom-errors/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/custom-errors/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/custom-errors/demo.expected"
```

```bash
rustc --edition 2024 -D warnings --test examples/rust-intermediate/custom-errors/demo.rs -o target/quantity_tests
./target/quantity_tests
```

테스트는 양쪽 경계를 포함한 성공값, 변형에 저장된 데이터, `Display` 메시지, 내부 오류의 타입과 값을 검사합니다. 파서 자체의 메시지는 하드코딩하지 않습니다.

### 오류 변환이 없는 코드에서 진단 읽고 복구하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/custom-errors/missing_from.rs --out-dir target
```

```rust
--8<-- "examples/rust-intermediate/custom-errors/missing_from.rs"
```

아래는 컴파일 진단에서 확인할 핵심 문자열입니다.

```text
--8<-- "examples/rust-intermediate/custom-errors/missing_from.compile_fail"
```

이 변환을 파싱 위치에서만 적용하려면 `map_err(QuantityError::Parse)`를 붙입니다. 이제 `?`에 도달할 때 오류 타입이 이미 `QuantityError`입니다. 이 복구 예제는 컴파일 오류의 원인인 변환 단계만 다룹니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/custom-errors/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/custom-errors/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/custom-errors/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/custom-errors/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 주문마다 상한을 받을 수 있도록 확장합니다.

```rust
--8<-- "examples/rust-intermediate/custom-errors/practice_starter.rs"
```

### 1단계 · 세 가지 오류 표현하기

변환 실패, 수량 0, 상한 초과를 각각 변형으로 만들고 `Display`와 `Error`를 구현합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/custom-errors/practice_solution.rs:errors"
    ```

    상한 초과 오류에 실제 수량과 상한을 함께 저장하면 메시지 출력과 분기에서 두 값을 쓸 수 있습니다.

### 2단계 · 주문별 상한 적용하기

`parse_quantity(input, max)`를 작성합니다. `From`과 `?`로 변환 오류를 처리하고, 0이면 `Zero`, `max`보다 크면 `AboveLimit`를 반환합니다. 상한 0을 주면 허용되는 수량은 없습니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/custom-errors/practice_solution.rs:parse"
    ```

    `0` 패턴을 먼저 검사합니다. 양수에서 상한과 같은 값은 가드를 통과하지 않으므로 성공입니다.

### 3단계 · 값과 오류 메시지 검사하기

상한을 5로 두고 정상값, 양쪽 경계, 숫자가 아닌 입력, 0, 상한 초과를 확인합니다. 실패 종류, `Display` 결과와 원인 유무를 각각 검사하세요.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/custom-errors/practice_solution.rs:cases"
    ```

    `matches!`는 오류 종류와 저장된 값을 확인합니다. `to_string()`은 `Display`가 정한 메시지를 검사하는 데 씁니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/custom-errors/practice_solution.rs --out-dir target
./target/practice_solution
```

편집본은 `target/practice.rs`로 빌드하고 `./target/practice`로 실행합니다.

```text
--8<-- "examples/rust-intermediate/custom-errors/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 예제의 수량 0은 어느 단계에서 거절되나요?"
    ??? success "정답과 해설"
        변환은 성공합니다. 범위 검사에서 `OutOfRange { value: 0 }`를 반환합니다.

??? question "Q2. Display와 Error::source는 각각 무엇을 제공하나요?"
    ??? success "정답과 해설"
        `Display`는 이 오류의 메시지를 작성합니다. `source`는 감싼 하위 오류가 있을 때 그 참조를 반환합니다.

??? question "Q3. parse::<u32>()?에서 변환이 실패하면 범위 검사는 실행되나요?"
    ??? success "정답과 해설"
        `?`가 `From`으로 변환한 오류를 즉시 반환하므로 범위 검사에는 도달하지 않습니다.

??? question "Q4. 누락된 From을 파싱 호출 한 곳에서만 보완하려면 어떻게 하나요?"
    ??? success "정답과 해설"
        `parse::<u32>().map_err(QuantityError::Parse)?`로 쓸 수 있습니다. `map_err`가 기존 오류를 해당 열거형 변형으로 감쌉니다.

??? question "Q5. 상한 5인 실습에서 5와 6의 결과는 어떻게 다른가요?"
    ??? success "정답과 해설"
        `"5"`는 `Ok(5)`입니다. `"6"`은 `AboveLimit { value: 6, max: 5 }`를 담은 `Err`이며 하위 원인이 없습니다.

## 한 장 요약

- 변환 오류는 원래 `ParseIntError`를 보관하고 검증 오류는 규칙을 어긴 값을 보관합니다.
- `Display`는 메시지, `Error::source`는 원인, `From`은 오류 타입 간 변환을 맡습니다.
- 성공값, 범위 경계, 오류 종류와 표시 메시지를 함께 검사합니다.
- 다음 [12강 Box](box.md)에서는 `Box<T>`에 소유권을 맡겨 재귀 리스트를 표현합니다.

## 더 읽기

- [Rust Book · Result로 복구 가능한 오류 다루기](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)
- [표준 라이브러리 · fmt::Display](https://doc.rust-lang.org/std/fmt/trait.Display.html)
- [표준 라이브러리 · Error::source](https://doc.rust-lang.org/std/error/trait.Error.html#method.source)
- [표준 라이브러리 · From](https://doc.rust-lang.org/std/convert/trait.From.html)
