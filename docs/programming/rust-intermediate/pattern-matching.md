# 06. 패턴 매칭

예상 소요 40분 · 선행 지식 [입문 05강 구조체](../rust/structs-and-methods.md), [06강 열거형](../rust/enums-and-match.md), [중급 01강 이동](ownership-and-partial-moves.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    중첩 패턴으로 열거형 안의 필드를 꺼내고, `match`는 가능한 값을 모두 처리하며, `let ... else`는 한 패턴이 실패한 경로에서 빠져나옵니다.

## 이번 강의의 목표

- 구조체를 담은 열거형을 구조 분해하고 공유 참조로 필드를 빌린다.
- 가드가 거짓일 때 다음 패턴으로 넘어가는 흐름과 누락 검사 결과를 예측한다.
- `let ... else`에서 `return`과 `continue`가 각각 어느 경로를 종료하는지 설명한다.

## 먼저 예측해 보기

우선순위 5 이상만 처리하는 `Queued` 가드와 `Idle` 분기가 있습니다. 우선순위가 4인 `Queued`를 어느 분기가 받아야 할까요?

## 이론 1. 열거형과 구조체를 한 패턴에서 열기

`Event::Queued(Job { label, priority })`는 바깥의 `Queued` 변형을 확인하고 안쪽의 `Job`을 구조 분해합니다. `Job { label, .. }`은 `label`만 바인딩하고 나머지 필드를 생략합니다.

```rust
--8<-- "examples/rust-intermediate/pattern-matching/demo.rs:types"
```

`event: &Event`에 구조 패턴을 맞추면 기본 바인딩 모드가 참조로 바뀝니다. `label`은 `&String`, `priority`는 `&u8`로 바인딩되므로 가드에서 `*priority`로 숫자를 읽습니다.

!!! warning "흔한 오해"
    소유한 `event`에 패턴을 적용하면 `String` 필드가 이동할 수 있습니다. `&event`를 쓰면 원본을 다시 쓸 수 있습니다.

## 이론 2. 가드와 기본 패턴으로 누락 막기

`match`는 위에서부터 패턴을 검사합니다. 패턴이 맞으면 `if` 가드를 평가하며, 거짓이면 다음 분기를 검사합니다. 예제에서 우선순위 5는 첫 분기, 우선순위 4는 가드 없는 두 번째 `Queued` 분기로 갑니다. 마지막 `_`는 아직 처리되지 않은 `Idle`과 `Stopped`를 받습니다.

```rust
--8<-- "examples/rust-intermediate/pattern-matching/demo.rs:match"
```

`_`는 어떤 값과도 맞고 값을 이름에 바인딩하지 않습니다. 새 변형이 추가될 때마다 처리를 검토하려면 복구 예제처럼 변형을 나열합니다.

!!! warning "흔한 오해"
    누락 검사에서 가드 분기는 해당 패턴 전체를 처리한다고 인정되지 않습니다. 남은 값의 분기가 빠지면 E0004가 발생합니다.

## 이론 3. let ... else로 실패 경로에서 빠져나가기

`let ... else`는 패턴 하나를 성공 경로로 삼습니다. 성공하면 끝의 세미콜론 뒤에서 바인딩을 쓰고, 실패하면 `else` 블록이 실행됩니다. 다음 예제에서 `Idle`과 `Stopped`는 라벨이 없음을 출력한 뒤 `return`으로 현재 함수에서 나갑니다.

```rust
--8<-- "examples/rust-intermediate/pattern-matching/demo.rs:let_else"
```

반복문에서는 `continue`로 현재 반복을 끝냅니다.

!!! warning "흔한 오해"
    `else`에서 로그만 출력하고 끝나면 바인딩 없이 다음 줄에 도달합니다. 이 분기는 현재 경로에서 빠져나가야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/pattern-matching/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/pattern-matching/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/pattern-matching/demo.expected"
```

### 컴파일 실패 확인하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/pattern-matching/guard_without_fallback.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/pattern-matching/let_else_falls_through.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/pattern-matching/moved_label.rs --out-dir target
```

첫 파일은 가드가 거짓인 `Queued`를 빠뜨렸습니다.

```rust
--8<-- "examples/rust-intermediate/pattern-matching/guard_without_fallback.rs"
```

```text
error[E0004]: non-exhaustive patterns
```

두 번째 파일은 로그 출력 뒤 `label` 없이 다음 줄로 진행합니다.

```rust
--8<-- "examples/rust-intermediate/pattern-matching/let_else_falls_through.rs"
```

```text
error[E0308]: `else` clause of `let...else` does not diverge
```

세 번째 파일은 부분 이동 뒤 `event` 전체를 빌립니다.

```rust
--8<-- "examples/rust-intermediate/pattern-matching/moved_label.rs"
```

```text
error[E0382]: borrow of partially moved value
```

복구 파일은 가드 뒤에 가드 없는 `Queued` 분기를 추가합니다. `let ... else`는 `&event`에서 라벨을 빌리고, 불일치하면 `continue`로 다음 반복으로 넘어갑니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/pattern-matching/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/pattern-matching/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/pattern-matching/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/pattern-matching/practice_starter.rs`를 `target/practice.rs`로 복사합니다.

```rust
--8<-- "examples/rust-intermediate/pattern-matching/practice_starter.rs"
```

### 1단계 · 센서 이벤트 구조 분해하기

`describe(&Event) -> String`에서 `match`로 `Event::Reading`의 센서 이름과 측정값을 빌립니다. 모든 측정값을 `normal: 이름=값`으로 표시하고 `_`에서 `offline`을 반환합니다. 첫 반복문에 적용합니다.

??? success "1단계 답안"
    ```rust
    fn describe(event: &Event) -> String {
        match event {
            Event::Reading(Reading { sensor, value }) => format!("normal: {sensor}={value}"),
            _ => String::from("offline"),
        }
    }
    ```

    `for event in &events` 안에서 `println!("{}", describe(event));`를 호출합니다. 센서 이름은 `&String`으로 바인딩됩니다.

### 2단계 · 경계값에 가드 붙이기

20 이상이면 `high: 이름=값`을 출력합니다. 20과 19의 결과를 비교합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/pattern-matching/practice_solution.rs:describe"
    ```

    가드는 20을, 다음 분기는 19를 받습니다. 순서를 바꾸면 일반 패턴이 모든 측정값을 받습니다.

### 3단계 · 라벨만 꺼내고 원본 다시 읽기

`let ... else`로 센서 이름을 빌립니다. `Offline`이면 `continue`하고, 순회 뒤 첫 이벤트를 다시 출력합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/pattern-matching/practice_solution.rs:labels"
    ```

    공유 참조 순회 뒤에도 배열을 읽을 수 있습니다.

`rustc --edition 2024 -D warnings target/practice.rs --out-dir target`으로 편집본을 빌드하고 `./target/practice`를 실행합니다. 아래 명령은 완성 답안을 실행합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/pattern-matching/practice_solution.rs --out-dir target
./target/practice_solution
```

```text
--8<-- "examples/rust-intermediate/pattern-matching/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 참조를 구조 분해하면 label과 priority의 타입은 무엇인가요?"
    `&Event`를 검사합니다.

    ??? success "정답과 해설"
        `label`은 `&String`, `priority`는 `&u8`입니다. 구조 패턴이 공유 참조에 맞으면서 필드도 공유 참조로 바인딩됩니다.

??? question "Q2. 우선순위 4가 첫 가드를 통과하지 못하면 어디로 가나요?"
    `Queued`의 가드 조건은 `*priority >= 5`입니다.

    ??? success "정답과 해설"
        다음 가드 없는 `Queued` 분기에서 처리합니다. 가드 실패는 전체 `match`를 종료하지 않습니다.

??? question "Q3. 가드가 붙은 Queued와 Idle만 나열하면 왜 E0004가 발생하나요?"
    `guard_without_fallback.rs`의 열거형에는 변형이 두 개 있습니다.

    ??? success "정답과 해설"
        가드 분기는 `Queued` 전체를 처리한다고 인정되지 않습니다. 예를 들어 우선순위 4가 남으므로 가드 없는 분기가 필요합니다.

??? question "Q4. 반복문에서 let ... else의 실패 경로만 건너뛰려면 어떻게 하나요?"
    다음 입력도 처리합니다.

    ??? success "정답과 해설"
        `else` 블록에 `continue;`를 씁니다. 다음 반복에서 패턴을 다시 검사합니다. `return`은 함수에서 나갑니다.

??? question "Q5. 소유한 이벤트의 String 필드를 꺼낸 뒤 열거형 전체를 다시 빌릴 수 있나요?"
    `moved_label.rs`의 `= event`를 생각합니다.

    ??? success "정답과 해설"
        `String`이 부분 이동해 전체를 빌릴 수 없습니다. `= &event`로 필드를 빌리면 전체를 다시 읽을 수 있습니다.

## 한 장 요약

- 열거형 변형과 내부 구조체를 한 패턴으로 열고 `..`로 필요 없는 필드를 생략합니다.
- 가드 실패는 다음 분기로 이어집니다. 모든 값을 처리하도록 가드 없는 분기로 범위를 채웁니다.
- `let ... else`의 성공 바인딩을 이후에 쓰기 위해 실패 분기는 `return`이나 `continue`로 빠져나갑니다.
- [07강 클로저](closures.md)에서 작업 목록을 빌려 읽거나 소유권을 넘기는 클로저를 작성합니다.

## 더 읽기

- [Rust Reference · 패턴, 구조 분해와 바인딩 모드](https://doc.rust-lang.org/reference/patterns.html)
- [Rust Reference · match 표현식과 가드](https://doc.rust-lang.org/reference/expressions/match-expr.html)
- [Rust Reference · let 문과 else 종료 조건](https://doc.rust-lang.org/reference/statements.html#let-statements)
- [The Rust Programming Language · 구조 분해, 나머지 필드와 가드](https://doc.rust-lang.org/book/ch19-03-pattern-syntax.html)
