# 04. Send·Sync

예상 소요 55분 · 선행 지식 [중급 05강 Trait Bound·where](../rust-intermediate/trait-bounds-and-where.md), [중급 07강 클로저](../rust-intermediate/closures.md), [심화 03강 Cell·RefCell](cell-and-refcell.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    `Send`는 값을 스레드 사이에 옮길 수 있는 조건이고, `Sync`는 공유 참조를 그 경계 너머로 옮길 수 있는 조건입니다.

## 이번 강의의 목표

- `T: Send`와 `T: Sync`를 값과 참조로 구분한다.
- 작은 제네릭 바운드와 컴파일 진단으로 `Rc`, `Cell`, `RefCell`, `Arc<Mutex<_>>`의 성질을 확인한다.
- 스레드에서 단독으로 소유할 상태와 여러 스레드가 함께 접근할 상태를 나누어 표현한다.

## 먼저 예측해 보기

`Cell<u32>`의 소유권을 통째로 옮기는 경우와, 원래 소유자가 유지하는 `Cell<u32>`에 대한 공유 참조를 넘기는 경우를 비교합니다. 두 경우에서 같은 트레이트가 필요할까요?

## 이론 1. 값과 참조의 바운드 읽기

```rust
--8<-- "examples/rust-advanced/send-and-sync/demo.rs:bounds"
```

`T: Send`이면 소유한 `T`를 다른 스레드로 보낼 수 있습니다. `T: Sync`는 `&T: Send`와 동치입니다. 배타적 참조 `&mut T`의 `Send` 조건은 `T: Send`입니다. 빈 함수의 호출만으로 타입 바운드를 검사할 수 있습니다. 수명은 별도의 조건입니다. 예를 들어 `thread::spawn`의 클로저와 반환값에는 `Send`와 함께 `'static` 바운드가 있습니다.

!!! warning "흔한 오해"
    바운드를 만족하는 타입의 지역 변수를 빌려도 그 참조가 더 오래 살아 있게 되는 것은 아닙니다. `&String`이 `Send`이어도 지역 변수에서 만든 참조의 수명은 그대로입니다.

## 이론 2. Rc와 셀의 실패 이유 나누기

`Send`와 `Sync`는 자동 트레이트입니다. 일반 구조체에서는 필드 타입들이 각각의 조건을 만족하는지가 중요합니다. 표준 라이브러리 타입은 명시적인 구현이나 제외 조건도 가질 수 있습니다. `Rc<T>`는 참조 카운트를 스레드 간에 동기화하지 않아 두 트레이트 모두 만족하지 않습니다. `Cell<T>`와 `RefCell<T>`는 `T: Send`이면 값을 보내는 것은 가능하지만, 공유 참조만으로 동기화 없이 상태를 바꿀 수 있어 `Sync`가 아닙니다.

!!! warning "흔한 오해"
    클로저에 `move`를 붙여도 캡처한 값의 트레이트 구현은 바뀌지 않습니다. `move`는 캡처 방법을 정하고, 컴파일러는 실제로 캡처한 값의 타입에서 조건을 확인합니다.

## 이론 3. 공유 소유권과 값 접근을 각각 동기화하기

```rust
--8<-- "examples/rust-advanced/send-and-sync/demo.rs:containers"
```

`Arc<T>`는 동기화된 참조 카운트를 사용합니다. 기본 할당자를 쓰는 `Arc<T>`가 `Send`와 `Sync`를 만족하려면 내부 `T`도 두 조건을 충족해야 합니다. `Arc<RefCell<u32>>`에서 `RefCell<u32>`는 `Sync`가 아니므로 이 조건을 통과하지 못합니다. `Mutex<T>`는 가드를 가진 한 스레드에 접근을 허용합니다. `T: Send`인 값에는 `Mutex<T>`가 `Send + Sync`가 될 수 있어 `Arc<Mutex<T>>`로 소유권과 접근을 함께 다룰 수 있습니다.

!!! warning "흔한 오해"
    `Arc::clone`은 내부 데이터에 대한 잠금 없이 핸들만 추가합니다. 접근 순서와 데이터 갱신은 잠금 가드나 해당 타입의 API에 따릅니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-advanced/send-and-sync/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/send-and-sync/demo.rs"
```

```text
--8<-- "examples/rust-advanced/send-and-sync/demo.expected"
```

### Rc를 캡처한 클로저의 진단 확인하기

`spawn`에 전달한 클로저가 `Rc<i32>`를 소유합니다. 오류에서 처음 요구된 조건인 `Send`와 실패한 필드 타입을 찾습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/send-and-sync/rc_not_send.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/send-and-sync/rc_not_send.rs"
```

```text
--8<-- "examples/rust-advanced/send-and-sync/rc_not_send.compile_fail"
```

### Arc 안의 RefCell이 요구하는 조건 확인하기

`Arc`의 `Send` 검사에서 내부 `RefCell`에 대한 `Sync` 요구가 실패합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/send-and-sync/refcell_not_sync.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/send-and-sync/refcell_not_sync.rs"
```

```text
--8<-- "examples/rust-advanced/send-and-sync/refcell_not_sync.compile_fail"
```

### Cell 공유 참조와 소유권 비교하기

`&Cell<u32>: Send`를 요구하면 `Cell<u32>: Sync`가 필요하다는 도움말이 나옵니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/send-and-sync/cell_reference_not_send.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/send-and-sync/cell_reference_not_send.rs"
```

```text
--8<-- "examples/rust-advanced/send-and-sync/cell_reference_not_send.compile_fail"
```

### 단독 이동과 공유 갱신을 각각 복구하기

단독으로 값을 쓸 작업에는 `Cell` 자체를 옮깁니다. 양쪽이 같은 숫자를 읽거나 갱신해야 할 때는 `Arc<Mutex<_>>`를 사용합니다. `join`으로 완료를 기다린 후 출력하므로 이 예제의 결과는 실행 순서에 따라 바뀌지 않습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/send-and-sync/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/send-and-sync/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/send-and-sync/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/send-and-sync/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 한 스레드에 넘길 초안과 편집 횟수를 공유할 초안을 구분합니다.

```rust
--8<-- "examples/rust-advanced/send-and-sync/practice_starter.rs"
```

### 1단계 · 제네릭 바운드로 타입 확인하기

타입 정의 아래에 바운드 검사 함수와 `check_bounds`를 추가하세요. `main`에서 `check_bounds()`를 한 번 호출합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/send-and-sync/practice_solution.rs:assertions"
    ```

    `Draft`는 `Send` 검사를, `SharedDraft`는 두 검사를 통과합니다. `Draft`에서 공유 참조를 보낼 수 없는 이유는 앞의 진단에 나옵니다.

### 2단계 · 초안을 통째로 넘겨 단독 수정하기

자리 표시 줄을 지웁니다. `Draft`를 클로저로 옮겨 편집 수를 늘리고, `join`으로 돌려받은 값을 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/send-and-sync/practice_solution.rs:transfer"
    ```

    클로저 안에서 초안 전체를 사용합니다. 스레드가 완료될 때 반환받는 값은 편집 횟수이며 원래 초안을 가리키는 참조가 아닙니다.

### 3단계 · 공유 카운터를 갱신하고 원래 핸들로 읽기

`Arc` 핸들을 복제해 작업 스레드로 옮깁니다. 잠금을 얻어 1 증가시키고, 완료 뒤 원래 핸들로 읽습니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/send-and-sync/practice_solution.rs:update"
    ```

    갱신 문장 끝에서 잠금 가드를 반납합니다. 메인에서도 잠금을 얻은 뒤 숫자를 복사합니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/send-and-sync/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 소유한 String을 다른 스레드로 보낼 때 어느 트레이트가 필요한가요?"
    ??? success "정답과 해설"
        `Send`가 값의 이동을 허용합니다. 구체적인 스레드 실행 API는 수명 조건도 검사할 수 있습니다.

??? question "Q2. T: Sync와 동치인 참조 조건은 무엇인가요?"
    ??? success "정답과 해설"
        `&T: Send`입니다. 공유 참조를 보낼 수 있다는 것이 `Sync`의 정의입니다.

??? question "Q3. RefCell<String>을 통째로 보낼 수 있나요?"
    ??? success "정답과 해설"
        `String: Send`이므로 여기에 소유한 `RefCell<String>`도 보낼 수 있습니다. `RefCell<String>`은 `Sync` 조건을 만족하지 않으므로 공유 참조를 보내는 경우는 다릅니다.

??? question "Q4. Arc<RefCell<u32>>로 감싸면 다른 스레드에서 셀을 공유할 수 있나요?"
    ??? success "정답과 해설"
        `Arc`의 카운트 동기화는 내부 셀의 빌림 검사에 적용되지 않습니다. 내부 `RefCell<u32>`가 `Sync` 조건을 만족하지 않아 컴파일에서 거부됩니다.

??? question "Q5. 편집 횟수에 Arc<Mutex<u32>>를 쓰면 역할은 무엇인가요?"
    ??? success "정답과 해설"
        `Arc`가 소유권을 공유하고 `Mutex`는 한 번에 하나의 잠금 가드로 접근을 제어합니다. `u32: Send`라 필요한 조건을 만족합니다.

## 한 장 요약

- `Send`는 값의 이동, `Sync`는 공유 참조의 이동을 말합니다.
- 작은 컴파일 예제로 바운드를 검증하고, 진단에서 래퍼와 내부 타입의 조건을 확인합니다.
- [05강 스레드 spawn·scope·join](threads.md)에서 이동과 빌림을 두 가지 스레드 생성 방식에 적용합니다.

## 더 읽기

- [표준 라이브러리 · Send](https://doc.rust-lang.org/std/marker/trait.Send.html)
- [표준 라이브러리 · Sync](https://doc.rust-lang.org/std/marker/trait.Sync.html)
- [표준 라이브러리 · Arc](https://doc.rust-lang.org/std/sync/struct.Arc.html)
- [표준 라이브러리 · Mutex](https://doc.rust-lang.org/std/sync/struct.Mutex.html)
- [표준 라이브러리 · thread::spawn](https://doc.rust-lang.org/std/thread/fn.spawn.html)
