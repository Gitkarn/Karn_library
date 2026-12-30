# 05. 스레드 spawn·scope·join

예상 소요 50분 · 선행 지식 [04강 Send·Sync](send-and-sync.md), [중급 07강 클로저](../rust-intermediate/closures.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    작업에 필요한 값의 소유권과 수명을 보고 스레드 생성 방식을 고르고, 작업 결과와 패닉은 합류 지점에서 처리합니다.

## 이번 강의의 목표

- 소유한 값을 `thread::spawn`의 `move` 클로저에 넘긴다.
- `thread::scope` 안에서 지역 값을 빌리는 작업을 실행한다.
- `join`의 결과를 처리하고 출력 순서를 호출자에서 정한다.

## 먼저 예측해 보기

문자열을 만든 뒤 별도 스레드가 그 길이를 계산합니다. `spawn` 바로 다음 줄에서 `join`을 호출하면 스레드가 지역 문자열을 빌릴 수 있을까요? 문자열을 주 스레드에서도 다시 사용하려면 어떤 방식이 맞을까요?

## 이론 1. spawn에 소유권 넘기기

`thread::spawn`은 새 스레드를 시작하고 `JoinHandle<T>`를 돌려줍니다. 반환값이나 클로저가 스레드 사이를 지나므로 둘 다 `Send`를 만족해야 합니다. 또한 `'static` 바운드가 있으므로 호출자의 지역 변수를 빌린 채로 넘어갈 수 없습니다. 예제는 `String`을 `move` 클로저가 소유하도록 옮깁니다.

```rust
--8<-- "examples/rust-advanced/threads/demo.rs:spawn"
```

작업은 시작 시점부터 스케줄러에 맡겨집니다. 소유한 문자열은 작업 스레드에서 사용되고 길이는 `usize`로 돌아옵니다.

!!! warning "흔한 오해"
    `move`는 캡처한 값을 옮깁니다. 지역 변수를 가리키는 참조를 옮겨도 참조 대상의 수명이 늘어나지 않습니다.

## 이론 2. scope 안에서 지역 값 빌리기

`thread::scope`는 스코프가 반환되기 전에 내부 작업을 합류시킵니다. `scope.spawn`에 넘기는 클로저는 스코프 바깥의 `values`를 빌릴 수 있습니다. 아래에서 직접 합류하는 이유는 계산 결과를 스코프의 반환값으로 가져오기 위해서입니다.

```rust
--8<-- "examples/rust-advanced/threads/demo.rs:scope"
```

합류 뒤에도 호출자가 벡터를 소유합니다. 배타적 참조를 작업에 넘길 때는 다른 작업과 빌림이 겹치지 않도록 `split_at_mut`처럼 구간을 나눌 수 있습니다.

!!! warning "흔한 오해"
    스코프는 빌림이 유효한 기간을 정합니다. `Send` 제약과 공유 참조의 `Sync` 조건도 계속 적용됩니다.

## 이론 3. join에서 반환값과 패닉 확인하기

`join`은 지정한 스레드가 끝날 때까지 기다리고, 정상 종료면 `Ok(T)`, 스레드의 패닉이 풀리며 종료되면 패닉 페이로드를 담은 `Err`를 받습니다. 핸들을 버리면 일반 스레드는 분리됩니다. 스코프에서 직접 합류하지 않은 자식이 패닉하면 `thread::scope`가 패닉합니다.

두 작업의 출력 순서가 필요하면 작업 내부에서 바로 출력하는 대신 결과를 돌려주고 호출자가 정한 순서로 출력합니다. `join` 호출 순서는 작업 시작 순서를 제어하지 않습니다.

!!! warning "흔한 오해"
    `join`의 `Err`는 패닉을 뜻합니다. 작업의 정상 반환 타입이 `Result<T, E>`라면 `Ok(Err(E))`도 나올 수 있으므로 두 오류를 구별합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-advanced/threads/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/threads/demo.rs"
```

```text
--8<-- "examples/rust-advanced/threads/demo.expected"
```

두 반환값을 한 번만 출력합니다. 문자열 길이 결과와 벡터 합계는 두 스레드 중 어느 것이 먼저 실행되는지에 영향을 받지 않습니다.

### 지역 값을 spawn에서 빌려 보기

`join`이 바로 이어져도 `spawn`의 타입 바운드는 그대로입니다. 아래 코드는 `message`를 빌리는 클로저 때문에 E0373을 내며, 실행 파일은 만들어지지 않습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/threads/borrow_without_scope.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/threads/borrow_without_scope.rs"
```

```text
--8<-- "examples/rust-advanced/threads/borrow_without_scope.compile_fail"
```

### 스코프에서 빌리고 원래 소유자에서 출력하기

`scope.spawn`으로 바꾸고 계산 결과만 스코프 밖으로 돌려줍니다. 문자열 자체는 호출자가 계속 사용할 수 있습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/threads/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/threads/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/threads/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/threads/practice_starter.rs`를 `target/practice.rs`로 복사합니다. `use std::thread;`를 파일 위에 추가하고 두 기본 검사는 유지한 채 `main`을 세 단계로 확장합니다.

```rust
--8<-- "examples/rust-advanced/threads/practice_starter.rs"
```

### 1단계 · 레이블 작업을 시작하기

레이블을 소유한 작업에서 대문자로 바꾼 문자열을 반환합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/threads/practice_solution.rs:owned"
    ```

    `move`를 사용하므로 이후에는 처음의 `label`을 읽지 않고 핸들에서 새 값을 받습니다.

### 2단계 · 두 구간을 빌려서 합산하기

측정값을 둘씩 나눈 슬라이스에서 각각 합을 계산합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/threads/practice_solution.rs:borrowed"
    ```

    두 핸들에 모두 `join`을 호출한 뒤 결과를 확인합니다. `readings`는 스코프 밖에서도 사용할 수 있습니다.

### 3단계 · 호출자에서 결과 조합하기

레이블 핸들을 합류하고 원래 입력의 길이와 구간 합계를 한 줄로 출력합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/threads/practice_solution.rs:output"
    ```

    작업은 계산값만 돌려주므로 레이블이나 두 합계가 준비되는 순서가 출력에 드러나지 않습니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/threads/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. spawn 뒤에 곧바로 join하면 지역 참조를 넘길 수 있나요?"
    ??? success "정답과 해설"
        그렇게 해도 `spawn`의 `'static` 조건은 달라지지 않습니다. 지역 값을 빌려야 하면 `thread::scope` 안에서 작업을 시작합니다.

??? question "Q2. move가 참조를 캡처하면 대상까지 옮기나요?"
    ??? success "정답과 해설"
        참조 값만 클로저로 들어갑니다. 참조 대상의 소유권을 넘기려면 소유한 값 자체를 캡처해야 합니다.

??? question "Q3. 일반 JoinHandle을 버리면 스레드도 끝나나요?"
    ??? success "정답과 해설"
        스레드가 분리되어 계속 실행할 수 있습니다. 핸들을 유지하고 `join`해야 반환값을 받습니다.

??? question "Q4. 작업이 패닉하면 join은 어떤 값을 주나요?"
    ??? success "정답과 해설"
        패닉이 풀리며 스레드가 끝나면 `Err`를 받습니다. 페이로드를 기록하거나 상황에 맞는 오류로 바꿀 수 있습니다.

??? question "Q5. 두 핸들을 순서대로 join하면 작업의 출력도 그 순서인가요?"
    ??? success "정답과 해설"
        각 작업의 출력 시점은 스케줄링에 따라 달라집니다. 합류 후 호출자에서 순서를 정해 출력합니다.

## 한 장 요약

- 소유권을 작업에 주는 `spawn`과 지역 값을 빌릴 수 있는 `scope`를 구분합니다.
- `join`에서 결과와 패닉을 확인하고, 여러 결과를 호출자에서 조합합니다.
- [06강 Arc·Mutex](arc-and-mutex.md)에서는 작업들이 함께 갱신하는 값을 다룹니다.

## 더 읽기

- [표준 라이브러리 · thread::spawn](https://doc.rust-lang.org/std/thread/fn.spawn.html)
- [표준 라이브러리 · thread::scope](https://doc.rust-lang.org/std/thread/fn.scope.html)
- [표준 라이브러리 · JoinHandle::join](https://doc.rust-lang.org/std/thread/struct.JoinHandle.html#method.join)
