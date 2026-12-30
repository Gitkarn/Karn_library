# 02. 참조·라이프타임

예상 소요 35분 · 선행 지식 [입문 04강 빌림과 슬라이스](../rust/references-and-borrowing.md), [중급 01강 이동](ownership-and-partial-moves.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    라이프타임 표기는 반환 참조를 어느 입력에서 빌리는지와 호출자가 그 참조를 쓸 수 있는 범위를 시그니처로 표현합니다.

## 이번 강의의 목표

- 두 `&str` 중 하나를 반환하는 함수에 라이프타임을 명시한다.
- 입력 참조가 하나일 때와 메서드에서 생략된 라이프타임을 읽는다.
- 반환 참조의 마지막 사용 위치를 옮기거나 소유한 문자열을 만들어 범위 오류를 고친다.

## 먼저 예측해 보기

[준비 실습](preparation.md)의 `parse_quantity`는 입력을 빌려 소유한 수량을 반환했습니다. 이번에는 01강의 주문 라벨과 입력한 후보 중 하나를 `&str`로 그대로 돌려줍니다. 아래 시그니처로 충분할까요?

```rust
--8<-- "examples/rust-intermediate/references-and-lifetimes/missing_lifetime.rs:1:7"
```

## 이론 1. 반환 참조와 입력의 관계

`fn choose_label<'a>(left: &'a str, right: &'a str) -> &'a str`에서 `<'a>`는 라이프타임 매개변수를 선언합니다. 반환값은 어느 쪽 입력에서든 올 수 있습니다. 호출할 때 두 입력 참조가 모두 유효한 범위 안에서 반환값을 사용할 수 있도록 컴파일러가 `'a`를 정합니다. 예제는 `.len()`으로 UTF-8 **바이트 수**를 비교하고, 같으면 왼쪽을 반환합니다.

!!! warning "흔한 오해"
    같은 `'a`를 썼다고 해서 두 `String`을 동시에 만들거나 버려야 하는 것은 아닙니다. 표기는 값의 수명을 늘리지 않습니다. 두 후보가 여전히 유효한 공통 범위에서 빌려 쓸 수 있다는 관계를 나타냅니다.

## 이론 2. 함수와 메서드에서 생략되는 경우

1. 입력에서 생략한 라이프타임은 각각 별개의 매개변수가 됩니다.
2. 입력에 라이프타임이 하나만 있으면 생략한 반환 라이프타임에 그 값을 적용합니다. `fn clean_label(raw: &str) -> &str`는 `fn clean_label<'a>(raw: &'a str) -> &'a str`와 같습니다.
3. 여러 입력 라이프타임이 있어도 메서드의 수신자가 `&self` 또는 `&mut self`라면 생략한 반환 라이프타임은 수신자의 참조를 따릅니다. `fn visible_label(&self, mode: &str) -> &str`에서 반환 참조가 `mode`에 묶이지 않는 이유입니다.

!!! warning "흔한 오해"
    생략 규칙은 함수 본문을 읽고 반환 참조의 출처를 골라 주지 않습니다. 일반 함수의 두 `&str` 중 첫 번째만 반환하더라도 관계를 명시합니다. `fn saved_label<'a>(saved: &'a str, _typed: &str) -> &'a str`처럼 적으면 반환값을 쓸 때 두 번째 입력의 라이프타임은 제약이 되지 않습니다.

## 이론 3. 참조를 어디까지 쓸 수 있나

`saved`는 바깥에, `typed`는 안쪽 블록에 둡니다. `choose_label(&saved, &typed)`의 반환 참조는 두 값이 모두 유효한 안쪽에서 출력할 수 있습니다. 바깥에서 출력하면 이미 정리된 `typed`가 문제입니다(E0597). 참조 변수 `chosen`을 바깥에 선언해도 참조 대상이 거기까지 살아 있지는 않습니다.

!!! warning "흔한 오해"
    왼쪽이 더 길어도 컴파일러는 시그니처의 관계를 검사합니다. 빌림은 필요한 마지막 사용까지만 이어질 수 있으므로, 출력만 필요하다면 마지막 사용을 안쪽으로 옮깁니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/references-and-lifetimes/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/references-and-lifetimes/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/references-and-lifetimes/demo.expected"
```

`chosen`의 마지막 사용은 안쪽 블록에 있습니다. `left`는 `saved`에서만 빌렸으므로 블록 밖에서도 그대로 쓸 수 있습니다.

### 컴파일 실패 확인하기

다음 명령에서 첫 번째는 반환 관계가 빠져 E0106, 두 번째는 반환 참조가 안쪽 블록을 벗어나 E0597을 냅니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/references-and-lifetimes/missing_lifetime.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/references-and-lifetimes/escaped_reference.rs --out-dir target
```

```text
error[E0106]: missing lifetime specifier
```

```rust
--8<-- "examples/rust-intermediate/references-and-lifetimes/escaped_reference.rs"
```

```text
error[E0597]: `typed` does not live long enough
```

E0106은 예시처럼 두 입력과 출력에 같은 `'a`를 기입해 복구합니다. E0597은 예시처럼 블록 안에서 사용하거나, 2단계처럼 안에서 `String`을 만들어 바깥으로 넘겨 복구합니다.

## 직접 해 보기

`examples/rust-intermediate/references-and-lifetimes/practice_starter.rs`를 `target/practice.rs`로 복사해 편집합니다. `Draft`는 등록할 주문의 라벨을 소유합니다.

```rust
--8<-- "examples/rust-intermediate/references-and-lifetimes/practice_starter.rs"
```

### 1단계 · 두 후보 중 하나 빌려 반환하기

`choose_label`이 두 값의 앞뒤 공백을 제거한 뒤 바이트 수를 비교하게 합니다. `"  pickup  "`과 `" stock "`를 넣어 `longer=pickup`을 확인합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/references-and-lifetimes/practice_solution.rs:choose"
    ```

    `trim()`의 결과는 원래 입력에서 빌린 슬라이스입니다. `println!("longer={}", choose_label("  pickup  ", " stock "));`로 확인합니다.

### 2단계 · 선택한 내용을 블록 밖에서 쓰기

안쪽 블록에서 지역 문자열 `typed`와 `saved.label`을 비교합니다. 선택한 내용을 블록 밖에서 `owned=pickup`으로 출력합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/references-and-lifetimes/practice_solution.rs:owned"
    ```

    `&str`이 유효할 때 `to_owned()`로 `String`을 만듭니다. 이 `String`의 소유자는 바깥의 `chosen`입니다.

### 3단계 · 메서드의 생략 규칙 확인하기

`visible_label` 메서드에 안쪽 블록의 `mode`를 넘깁니다. `"hide"`에는 `"hidden"`, 그 외에는 다듬은 라벨을 반환합니다. 바깥에서 참조를 출력한 뒤 `saved.label`을 `"restock"`으로 바꿉니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/references-and-lifetimes/practice_solution.rs:method"
    ```

    ```rust
    --8<-- "examples/rust-intermediate/references-and-lifetimes/practice_solution.rs:last_use"
    ```

    `mode`가 정리되어도 반환 참조는 살아 있는 `saved`에 묶입니다. 마지막 출력 뒤에는 이 참조를 다시 쓰지 않으므로 라벨을 수정할 수 있습니다.

복사본은 `rustc --edition 2024 -D warnings target/practice.rs --out-dir target`으로 빌드해 `./target/practice`를 실행합니다. 전체 답안도 실행합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/references-and-lifetimes/practice_solution.rs --out-dir target
./target/practice_solution
```

```text
--8<-- "examples/rust-intermediate/references-and-lifetimes/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 01강 복습. 주문의 라벨을 String으로 이동하면 주문 전체를 빌릴 수 있나요?"
    `let label = order.label;` 직후를 생각합니다.

    ??? success "정답과 해설"
        빌릴 수 없습니다. 라벨을 옮긴 것은 부분 이동입니다. 라벨을 읽고 주문도 다시 쓸 때는 `order.label.as_str()`로 빌릴 수 있습니다.

??? question "Q2. 반환 참조는 어느 입력의 라이프타임을 따르나요?"
    `fn visible_label(&self, mode: &str) -> &str`의 반환값을 생각합니다.

    ??? success "정답과 해설"
        `&self`를 따릅니다. 메서드의 참조 수신자 규칙을 적용하므로 `mode`와 같은 라이프타임일 필요는 없습니다.

??? question "Q3. 'a를 여러 곳에 붙이면 블록 밖에서도 쓸 수 있나요?"
    두 후보 중 하나가 안쪽 블록 소유의 `String`이라면 어떻게 되나요?

    ??? success "정답과 해설"
        두 후보에서 공통으로 유효한 범위에서 사용합니다. 표기는 안쪽 문자열의 정리 시점을 바꾸지 않습니다.

??? question "Q4. choose_label에 AX와 BY를 넣으면 무엇을 돌려주나요?"
    바이트 수가 같은 경우입니다.

    ??? success "정답과 해설"
        `"AX"`입니다. 두 후보의 바이트 수가 같아도 `>=`가 참이므로 왼쪽을 반환합니다.

??? question "Q5. 항상 저장된 값만 빌려 반환한다면 어떻게 선언하나요?"
    입력한 값 `typed`가 먼저 정리되어도 결과를 쓰려고 합니다.

    ??? success "정답과 해설"
        `fn saved_label<'a>(saved: &'a str, _typed: &str) -> &'a str`로 첫 번째 입력과 반환만 연결합니다.

## 한 장 요약

- 반환된 `&str`의 사용 범위는 함수 시그니처가 입력과 연결하는 라이프타임에 따릅니다.
- 두 후보 중 하나를 빌려 반환할 때는 두 입력과 반환에 같은 라이프타임을 적습니다.
- 입력 라이프타임이 하나이거나 수신자가 참조인 메서드는 반환 라이프타임을 생략할 수 있습니다.
- 더 오래 써야 하는 문자열은 원본을 빌릴 수 있을 때 소유할 값으로 변환합니다.
- [03강 제네릭](index.md#학습-경로)은 예정입니다. 다음 주제는 타입 매개변수입니다.

## 더 읽기

- [The Rust Programming Language · 라이프타임으로 참조 검증](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html)
- [Rust Reference · 라이프타임 생략](https://doc.rust-lang.org/reference/lifetime-elision.html)
