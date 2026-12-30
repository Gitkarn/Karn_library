# 02. Drop과 자원 관리

예상 소요 50분 · 선행 지식 [중급 01강 소유권·이동 심화](../rust-intermediate/ownership-and-partial-moves.md), [중급 11강 사용자 정의 오류](../rust-intermediate/custom-errors.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    자원을 가드에 소유시키면 정상 종료나 오류 반환에서 가드가 정리될 때 자원도 함께 반환됩니다.

## 이번 강의의 목표

- 지역 변수와 구조체 필드의 소멸 순서를 구분한다.
- 값을 이동했을 때와 `std::mem::drop`에 넘겼을 때의 차이를 설명한다.
- 예약 가드를 구현하고 오류 반환 뒤에 자원을 다시 쓸 수 있는지 확인한다.

## 먼저 예측해 보기

블록에서 지역 변수 `early`를 먼저 만들고, 다음으로 `first`와 `second` 두 필드가 있는 `frame`을 만듭니다. 블록이 끝나면 어느 변수가 먼저 정리될까요? `frame`의 두 필드에도 지역 변수와 같은 순서를 적용해도 될까요?

## 이론 1. 지역 변수와 필드의 소멸 순서

```rust
--8<-- "examples/rust-advanced/drop-and-resource-management/demo.rs:fields"
```

같은 블록의 초기화된 지역 변수는 선언의 역순으로 소멸합니다. 예제에서는 `_frame`이 `_early`보다 먼저 정리됩니다. `Frame`은 먼저 자기 `Drop::drop` 본문을 실행하므로 본문에서 두 필드를 읽을 수 있습니다. 이후 필드가 선언 순서인 `first`, `second` 차례로 자동 소멸합니다. 바깥 블록의 `_outer`는 안쪽 블록에서 살아남습니다.

!!! warning "흔한 오해"
    소멸 순서를 메모리 오프셋으로 추론하지 않습니다. 기본 표현에서 필드가 메모리에 어느 순서로 놓이든 구조체 필드는 선언 순서로 소멸합니다.

## 이론 2. 소유권 이동과 명시적인 반환

```rust
--8<-- "examples/rust-advanced/drop-and-resource-management/demo.rs:early"
```

`let owner = original;`로 값의 소유권을 옮길 때는 소멸자가 실행되지 않습니다. `drop(owner)`는 값을 인수로 소비하는 `std::mem::drop` 함수입니다. 소멸은 그 호출 중에 일어나므로 다음 출력 전에 자원이 반환됩니다. 복사 가능한 값이나 가드를 가리키는 참조를 넘기면 원래 소유자가 소비되지 않습니다. 가드를 해제하려면 가드 자체를 넘기세요.

!!! warning "흔한 오해"
    `value.drop()`으로 `Drop::drop` 메서드를 직접 부르면 컴파일 오류가 납니다. `drop(value)`를 호출하면 소유권을 넘겨 소멸 후 재사용도 막을 수 있습니다.

## 이론 3. RAII 가드로 오류 경로도 처리하기

자원 획득과 소유자의 수명을 연결하는 방식을 RAII라고 부릅니다. 예를 들어 `File`은 소유자가 소멸할 때 핸들을 닫습니다. 이 강의에서는 파일 대신 `busy` 표시를 빌린 예약 가드를 사용합니다. 획득에 성공하면 가드가 상태를 `true`로 유지하고, 가드의 `Drop`이 `false`로 복구합니다. 획득 뒤 파싱에서 `?`가 오류로 반환해도 가드의 스코프를 떠나므로 예약이 풀립니다.

소멸자는 `Result`를 반환할 수 없습니다. 쓰기 실패를 호출자가 알아야 한다면 반환 전에 버퍼 쓰기 오류를 전달하는 `flush`나 필요한 경우 `sync_all` 같은 명시적 API를 호출하고 결과를 확인합니다. `Drop`에서 패닉도 피합니다. 이미 패닉을 되감는 중에 다시 패닉하면 프로세스가 중단될 수 있습니다.

!!! warning "흔한 오해"
    모든 종료에서 소멸자가 실행되지는 않습니다. `panic = "unwind"`로 스코프를 빠져나갈 때는 가드가 정리되지만, 프로세스를 즉시 종료하거나 `mem::forget`으로 값을 소비하면 `Drop`에 의존한 정리를 기대할 수 없습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-advanced/drop-and-resource-management/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/drop-and-resource-management/demo.rs"
```

```text
--8<-- "examples/rust-advanced/drop-and-resource-management/demo.expected"
```

### 소멸자 직접 호출의 진단 확인하기

`trace.drop()`는 컴파일 단계에서 거부됩니다. `Drop::drop`은 언어가 실행하는 메서드입니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/drop-and-resource-management/explicit_destructor.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/drop-and-resource-management/explicit_destructor.rs"
```

```text
--8<-- "examples/rust-advanced/drop-and-resource-management/explicit_destructor.compile_fail"
```

### 가드를 소비해 정리하기

가변 바인딩을 없애고 `drop(trace)`로 가드 소유권을 넘깁니다. 출력으로 다음 작업 전에 반환이 끝나는지 확인합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/drop-and-resource-management/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/drop-and-resource-management/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/drop-and-resource-management/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/drop-and-resource-management/practice_starter.rs`를 `target/practice.rs`로 복사합니다. `bool`로 한 슬롯의 예약 상태를 표현합니다. 실습의 가드는 살아 있는 동안 상태의 배타적 참조를 유지합니다.

```rust
--8<-- "examples/rust-advanced/drop-and-resource-management/practice_starter.rs"
```

### 1단계 · 빈 슬롯 예약하기

`acquire`의 자리 표시 코드를 바꿉니다. 이미 바쁘면 `Err("busy")`를 반환하고, 비어 있으면 예약 표시를 켠 뒤 그 참조를 가진 가드를 반환합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/drop-and-resource-management/practice_solution.rs:acquire"
    ```

    처음부터 바쁜 상태는 외부에서 슬롯이 이미 사용 중인 경우를 모델링합니다. 가드가 살아 있는 동안에는 같은 `&mut bool`로 새 예약을 요청할 수 없습니다.

### 2단계 · 소멸 시 예약 반환하기

`Drop` 구현에서 가드가 빌린 예약 상태를 초기화합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/drop-and-resource-management/practice_solution.rs:release"
    ```

    이 위치에서만 반환하면 성공과 실패 경로마다 상태를 초기화하는 코드를 쓰지 않아도 됩니다.

### 3단계 · 오류 반환 뒤 같은 슬롯 재사용하기

`process`의 파싱 결과를 `let number = input.parse().map_err(|_| "invalid number")?;`로 꺼낸 뒤 `Ok(number)`를 반환합니다. `main`의 자리 표시 코드를 바꾸고 거부·실패·성공 순서로 검사하세요.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/drop-and-resource-management/practice_solution.rs:retry"
    ```

    파싱 실패에서 슬롯이 풀렸는지 관찰한 뒤 같은 슬롯으로 정상 입력을 처리합니다. 정상 반환 뒤에도 상태가 비어 있어야 합니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/drop-and-resource-management/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 소유권을 새 변수로 이동하는 순간 자원이 해제되나요?"
    ??? success "정답과 해설"
        이동은 어느 변수가 값을 소유하는지를 바꿉니다. 새 소유자가 소멸할 때 값이 정리됩니다.

??? question "Q2. 가드를 스코프 끝보다 먼저 반환하려면 무엇을 호출하나요?"
    ??? success "정답과 해설"
        `std::mem::drop(guard)`로 가드의 소유권을 넘깁니다. 이후 해당 가드는 다시 쓸 수 없습니다.

??? question "Q3. 지역 변수와 구조체 필드는 같은 순서로 소멸하나요?"
    ??? success "정답과 해설"
        같은 블록의 지역 변수는 역순이고 구조체 필드는 선언 순서입니다. 구조체의 `Drop::drop`이 있다면 그 본문은 필드 소멸 전에 실행됩니다.

??? question "Q4. ?로 오류를 반환하면 앞에서 만든 가드는 어떻게 되나요?"
    ??? success "정답과 해설"
        함수에서 반환하면서 해당 스코프를 나가므로 아직 소유 중인 가드는 정리됩니다. 실습에서는 예약 상태가 `false`로 복구됩니다.

??? question "Q5. 정리 동작을 프로그램의 모든 종료에서 보장할 수 있나요?"
    ??? success "정답과 해설"
        프로세스 즉시 종료나 `mem::forget`으로 소멸을 건너뛸 수 있습니다. 실패를 보고해야 하는 작업은 별도의 호출로 결과를 확인합니다.

## 한 장 요약

- 지역 변수와 구조체 필드의 소멸 순서를 읽고, 가드가 언제 반환되는지 판단합니다.
- `Drop`은 스코프를 벗어나는 경로의 정리를 한 곳에 모읍니다. `std::mem::drop`으로 시점을 앞당길 수 있습니다.
- [03강 Cell·RefCell 내부 가변성](cell-and-refcell.md)에서 가드의 소멸이 런타임 빌림을 어떻게 반납하는지 이어서 확인합니다.

## 더 읽기

- [Rust Reference · 소멸자와 드롭 스코프](https://doc.rust-lang.org/reference/destructors.html)
- [표준 라이브러리 · Drop](https://doc.rust-lang.org/std/ops/trait.Drop.html)
- [표준 라이브러리 · mem::drop](https://doc.rust-lang.org/std/mem/fn.drop.html)
- [표준 라이브러리 · File](https://doc.rust-lang.org/std/fs/struct.File.html)
