# 11. macro_rules! 위생과 평가 횟수

예상 소요 50분 · 선행 지식 [중급 07강 클로저](../rust-intermediate/closures.md), [입문 09강 모듈·패키지·테스트](../rust/modules-packages-and-tests.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    매크로 위생은 이름이 가리키는 대상을 정하고, 인수의 평가 횟수는 확장된 코드와 제어 흐름이 정합니다.

## 이번 강의의 목표

- 표현식과 식별자를 매칭하고 호출에 후행 쉼표를 허용한다.
- 정의 위치의 지역 이름과 호출 위치에서 넘긴 이름을 구분한다.
- 부작용이 있는 인수를 한 번 평가하도록 확장을 설계하고 결과를 확인한다.

## 먼저 예측해 보기

같은 이름의 `value`가 호출부와 매크로 내부에 있습니다. 호출자가 `value + next()`를 넘기면 어느 `value`를 더할까요? 확장에 `next()`가 들어간 자리가 두 곳이고 둘 다 평가되면 카운터는 몇 번 증가할까요?

## 이론 1. 매칭 규칙과 확장

`macro_rules!`의 각 규칙은 입력 형태를 기술하는 매처와 일치한 입력으로 코드를 만드는 전개부로 구성합니다. 첫 번째로 일치한 규칙을 사용합니다. `$value:expr`는 표현식, `$value:ident`는 식별자를 받습니다. `$(,)?`는 쉼표를 0회 또는 1회 받습니다.

예제의 `record_once!`는 두 표현식을 받아 블록 표현식으로 확장합니다. 블록 안에서 금액을 임시 변수에 넣고 로그에 기록한 뒤 마지막 식으로 값을 반환합니다.

```rust
--8<-- "examples/rust-advanced/macro-rules/demo.rs:rules"
```

!!! warning "흔한 오해"
    매처가 일치했다는 사실만으로 확장이 타입 검사에 성공하지는 않습니다. 예제는 값을 로그에 넣고 다시 사용하므로 u32처럼 복사할 수 있는 값을 전달합니다.

## 이론 2. 혼합 위치 위생과 지역 이름

선언적 매크로의 위생 규칙은 이름 종류에 따라 해석 위치가 다릅니다. 매크로 본문에 직접 적은 지역 변수와 레이블은 정의 위치의 문맥을 사용합니다. 호출부에서 넘긴 이름은 그 입력의 문맥을 유지합니다. 예제에서 `value + next(&calls)`의 `value`는 호출자의 10을 가리키고, 블록의 임시 `value`는 로그에 남길 결과 11을 담습니다.

지역 변수 외의 이름은 호출 위치에서 해석되는 경우가 있으므로, 같은 규칙을 모든 이름에 적용하면 안 됩니다. 다른 크레이트에서 호출하는 매크로가 자기 정의 크레이트 안의 항목을 참조해야 한다면 `$crate` 경로를 검토합니다. 항목의 공개 범위 검사는 그대로 적용됩니다.

```rust
--8<-- "examples/rust-advanced/macro-rules/demo.rs:call"
```

!!! warning "흔한 오해"
    지역 변수 이름을 매크로의 본문에 하드코딩해도 호출자의 변수에 자동으로 연결되지 않습니다. 호출자 이름이 필요하면 입력으로 받습니다.

## 이론 3. 부작용을 한 번만 만들기

매크로는 인수를 함수의 매개변수처럼 미리 평가하지 않습니다. 매크로가 `($input, $input)`으로 확장하고 튜플의 두 원소가 모두 평가되면 `next()`는 두 번 호출됩니다. 반대로 이 확장이 실행되지 않는 분기에 있으면 둘 다 실행되지 않습니다.

한 번 평가한 결과를 재사용할 때는 우선 `let saved = $input;`으로 묶고 다음 식에서 그 바인딩을 씁니다. 두 곳에 값의 소유권을 넘겨야 한다면 타입이 Copy인지 확인하거나 필요한 복제 비용을 명시합니다. `quiz_check.rs`는 같은 카운터를 각각 0에서 시작해 두 방식의 결과와 실제 호출 횟수를 비교합니다.

!!! warning "흔한 오해"
    위생은 지역 이름의 충돌을 다룹니다. 인수의 복제 횟수나 평가 순서까지 자동으로 제한해 주지는 않습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
```

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/macro-rules/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/macro-rules/demo.rs"
```

```text
--8<-- "examples/rust-advanced/macro-rules/demo.expected"
```

호출부의 `value`는 출력에서도 10이고, 로그에는 계산 결과 11만 들어갑니다. 카운터 단언은 표현식 평가 횟수를 검사합니다. 후행 쉼표를 빼도 같은 규칙에 일치합니다.

### 호출 위치의 지역 변수에 암묵적으로 접근하기

매크로 정의에는 `value`라는 지역 변수가 없지만 호출부에만 선언해 봅니다. 매크로가 호출자의 지역 문맥을 얻지 못해 E0425가 발생합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/macro-rules/hidden_name.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/macro-rules/hidden_name.rs"
```

```text
--8<-- "examples/rust-advanced/macro-rules/hidden_name.compile_fail"
```

### 식별자를 인수로 전달하기

호출부에서 `read_local!(value)`로 이름을 넘깁니다. `$value:ident`와 일치한 호출부 이름을 전개부에 삽입하면 올바른 변수를 읽습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/macro-rules/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/macro-rules/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/macro-rules/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/macro-rules/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 복사한 파일에 매크로 규칙을 추가하고 호출부에서 카운터를 비교합니다.

```rust
--8<-- "examples/rust-advanced/macro-rules/practice_starter.rs"
```

### 1단계 · 표현식을 받는 규칙 열기

`pair_once!`에서 표현식 하나와 선택적인 후행 쉼표를 받아 블록으로 확장합니다. 이 규칙의 본문은 다음 단계에서 채웁니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/macro-rules/practice_solution.rs:matcher"
    ```

    매처의 expr 지정은 숫자 리터럴, 함수 호출, 블록 식 같은 표현식을 받을 수 있게 합니다.

### 2단계 · 결과를 지역 변수에 한 번 저장하기

정수 표현식을 saved에 한 번 대입하고 튜플의 두 곳에 방금 얻은 정수를 씁니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/macro-rules/practice_solution.rs:binding"
    ```

    입력을 평가하는 자리는 대입의 오른쪽 한 곳입니다. 튜플에서는 Copy 타입인 정수 값을 재사용합니다.

### 3단계 · 동명 변수와 호출 횟수 검사하기

호출부에도 saved를 선언합니다. 블록 식에서 카운터를 올려 saved에 더하고 반환합니다. 튜플 결과와 호출부 이름, 호출 횟수를 모두 확인합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/macro-rules/practice_solution.rs:verify"
    ```

    입력의 saved는 호출자 지역 변수를 가리킵니다. 한 번만 증가하므로 두 원소는 모두 6입니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/macro-rules/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. expr과 ident가 받는 입력은 어떻게 다른가요?"
    ??? success "정답과 해설"
        expr은 `4 + next()` 같은 표현식을 받을 수 있습니다. ident는 이 예제처럼 지역 변수를 명시적으로 넘길 때 식별자 하나를 매칭합니다.

??? question "Q2. 호출부에 같은 이름이 있으면 매크로의 지역 변수가 충돌하나요?"
    ??? success "정답과 해설"
        매크로가 도입하는 지역 변수는 정의 쪽 문맥을 가지며, 매크로에 넘긴 이름은 입력 쪽 문맥을 유지합니다. 예제의 내부 value와 호출자의 value는 별개입니다.

??? question "Q3. 전개부에 인수가 두 번 나오면 언제 두 번 호출되나요?"
    ??? success "정답과 해설"
        실행 경로가 그 두 표현식을 모두 평가할 때입니다. 튜플의 두 원소에 next()를 직접 펼치면 둘 다 평가됩니다.

??? question "Q4. 값을 임시 변수에 담으면 무엇이 달라지나요?"
    ??? success "정답과 해설"
        인수 표현식은 초기화에서 한 번만 평가됩니다. 뒤에서 변수 값을 두 번 쓰는 것은 인수의 부작용을 다시 일으키지 않습니다.

??? question "Q5. 후행 쉼표를 두 개 전달해도 같은 규칙이 맞나요?"
    ??? success "정답과 해설"
        `$(,)?`는 하나까지 허용합니다. 그 형태의 규칙만 있다면 두 개는 일치하지 않습니다.

## 한 장 요약

- 메타변수는 호출부의 입력을 확장에 삽입합니다.
- 지역 이름의 위생과 부작용 평가 횟수를 각각 검사합니다.
- [12강 unsafe 안전 계약과 안전한 API 경계](unsafe-contracts.md)에서는 호출자가 맡아야 하는 조건을 명시합니다.

## 더 읽기

- [Rust Reference · Macros by example](https://doc.rust-lang.org/reference/macros-by-example.html)
- [Rust Reference · 위생](https://doc.rust-lang.org/reference/macros-by-example.html#hygiene)
- [Rust Reference · 반복](https://doc.rust-lang.org/reference/macros-by-example.html#repetitions)
- [Rust Reference · 피연산자 평가 순서](https://doc.rust-lang.org/reference/expressions.html#evaluation-order-of-operands)
