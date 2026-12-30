# 06. Arc·Mutex로 공유 상태 다루기

예상 소요 55분 · 선행 지식 [05강 스레드](threads.md), [02강 Drop과 자원 관리](drop-and-resource-management.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    `Arc`로 같은 값의 소유권을 공유하고 `Mutex` 가드의 범위를 줄여 잠금과 작업 완료 대기를 분리합니다.

## 이번 강의의 목표

- `Arc::clone`으로 같은 뮤텍스를 여러 작업에 전달한다.
- 임계 구역에서 상태를 바꾼 후 가드를 해제하고 `join`한다.
- 잠금 오염을 확인하고 상태를 복구할 수 있는 조건을 설명한다.

## 먼저 예측해 보기

부모가 카운터를 잠근 채 자식에게 같은 카운터를 갱신하라고 한 후 `join`을 호출합니다. 부모와 자식은 각각 무엇을 기다리나요? 어느 코드 줄 앞에서 잠금이 끝나야 할까요?

## 이론 1. Arc는 공동 소유, Mutex는 배타적 접근

`Arc::clone(&count)`는 같은 할당에 대한 새 핸들을 만듭니다. 각 스레드는 자기 핸들을 소유하고 마지막 강한 핸들이 사라지면 내부 값이 정리됩니다. 예제에서 `Mutex::lock`이 돌려준 `MutexGuard`가 있는 동안 해당 스레드가 카운터에 접근합니다.

```rust
--8<-- "examples/rust-advanced/arc-and-mutex/demo.rs:worker"
```

서로 다른 핸들에서 `lock`을 불러도 접근하는 카운터는 하나입니다. `*guard += 2`의 읽기와 쓰기는 같은 임계 구역 안에 있습니다.

!!! warning "흔한 오해"
    `Arc<T>`가 내부 `T`의 접근 규칙을 바꾸지는 않습니다. 공유 갱신은 `Mutex<T>` 등 상태에 맞는 동기화 수단이 담당합니다.

## 이론 2. 가드 범위와 합류 지점 나누기

가드를 담은 블록을 닫거나 `drop(guard)`를 호출하면 잠금이 풀립니다. 부모와 작업 스레드의 갱신 순서는 달라질 수 있지만 두 덧셈은 가드 아래에서 수행합니다.

```rust
--8<-- "examples/rust-advanced/arc-and-mutex/demo.rs:unlock"
```

부모가 필요한 데이터만 복사한 뒤 가드를 놓으면 작업 스레드가 같은 값을 잠글 수 있습니다. 잠금 경쟁을 기다리지 않고 검사할 때 `try_lock`은 `WouldBlock`을 반환할 수 있습니다.

!!! warning "흔한 오해"
    같은 잠금이 필요한 스레드를 기다리면서 가드를 유지하면 순환 대기가 생깁니다. `join`뿐 아니라 의존 작업의 채널 수신도 가드를 반납한 후에 수행하세요.

## 이론 3. 오염된 상태의 처리 선택하기

가드를 보유한 작업이 패닉하며 풀리면 일반적으로 `lock`은 `PoisonError`를 돌려줍니다. 가드는 오류 안에 있으므로 상태를 점검할 수 있습니다. 복구 기준이 없다면 호출자에게 오류를 전파합니다.

다음 카운터는 저장값을 0으로 초기화해도 되는 예입니다. 복구 시 가드를 소유한 채 값을 먼저 수정하고 `clear_poison`을 호출합니다. 다른 종류의 자원은 마지막 정상본이나 재계산 방법이 필요할 수 있습니다.

!!! warning "흔한 오해"
    `into_inner()`로 가드를 꺼내도 상태와 오염 표시는 그대로입니다. 오염 검출에는 예외가 있으므로 그것을 데이터 무결성의 유일한 근거로 삼을 수 없습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-advanced/arc-and-mutex/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/arc-and-mutex/demo.rs"
```

```text
--8<-- "examples/rust-advanced/arc-and-mutex/demo.expected"
```

갱신 순서는 출력하지 않습니다. 메인 스레드가 잠금을 놓고 합류한 뒤 최종 합계 5를 읽습니다.

### 패닉 이후 다음 잠금의 오류 보기

테스트용 작업은 가드를 쥔 상태에서 -1을 기록한 뒤 `resume_unwind`로 풀림을 재현합니다. 직접 합류하여 패닉을 확인하고, 다음 `lock`의 오류를 `main`까지 전달합니다. `resume_unwind`는 패닉 훅을 호출하지 않아 예측 가능한 진단을 볼 수 있습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/arc-and-mutex/poisoned_lock.rs --out-dir target
./target/poisoned_lock
```

```rust
--8<-- "examples/rust-advanced/arc-and-mutex/poisoned_lock.rs"
```

```text
--8<-- "examples/rust-advanced/arc-and-mutex/poisoned_lock.main_err"
```

### 불변식을 복구하고 오염 표시 지우기

이 카운터는 음수 값을 허용하지 않으며 초기화가 허용된다고 가정합니다. 오류에 담긴 가드를 꺼내 카운터를 0으로 설정한 다음 오염 표시를 지웁니다. 가드를 놓은 뒤 새로운 잠금으로 복구를 확인합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/arc-and-mutex/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/arc-and-mutex/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/arc-and-mutex/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/arc-and-mutex/practice_starter.rs`를 `target/practice.rs`로 복사하고 `std::sync::{Arc, Mutex}`와 `std::thread`를 가져옵니다. 배열 길이 검사를 유지한 상태에서 두 배치의 합을 공유 카운터에 누적합니다.

```rust
--8<-- "examples/rust-advanced/arc-and-mutex/practice_starter.rs"
```

### 1단계 · 공유 상태와 핸들 목록 준비하기

누적값 0을 `Arc<Mutex<_>>`에 담고 작업 핸들을 모을 벡터를 만듭니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/arc-and-mutex/practice_solution.rs:state"
    ```

    배치 데이터는 작업마다 따로 넘기고 누적값만 공유합니다.

### 2단계 · 배치 합을 잠금 밖에서 계산하기

배치마다 핸들을 복제해 넘기고 각 작업의 부분합을 누적합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/arc-and-mutex/practice_solution.rs:workers"
    ```

    합계를 계산하는 동안 다른 작업도 누적값을 잠글 수 있습니다. 잠금은 덧셈 구간에만 필요합니다.

### 3단계 · 가드 없이 합류하고 합계 읽기

작업을 모두 합류시킨 다음 메인 스레드가 최종값을 복사해서 출력합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/arc-and-mutex/practice_solution.rs:finish"
    ```

    잠금으로 생긴 임시 가드는 `let` 문이 끝날 때 해제되어 출력까지 유지되지 않습니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/arc-and-mutex/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. Arc::clone은 내부 카운터를 복사하나요?"
    ??? success "정답과 해설"
        강한 참조 수를 늘려 같은 할당을 참조하는 핸들을 만듭니다. 한 작업의 갱신이 나머지 핸들에서도 같은 값에 반영됩니다.

??? question "Q2. MutexGuard가 해제되는 시점은 언제인가요?"
    ??? success "정답과 해설"
        일반적으로 가드가 스코프를 나가거나 `drop`에 넘겨질 때입니다. 이름 붙인 가드의 마지막 사용만으로 해제 시점을 정할 수 없습니다.

??? question "Q3. 가드가 있을 때 try_lock은 언제 WouldBlock을 반환하나요?"
    ??? success "정답과 해설"
        잠금을 바로 얻을 수 없으면 `WouldBlock`을 돌려줍니다. 아래 작업으로 넘어갈지 재시도할지 호출자가 선택합니다.

??? question "Q4. PoisonError에서 가드를 꺼내면 곧바로 값을 써도 되나요?"
    ??? success "정답과 해설"
        갱신 도중 멈췄을 수 있으므로 상태를 검사하고 복구할 수 있는지 판단합니다. 상태를 고친 뒤에 오염 표시를 지울 수 있습니다.

??? question "Q5. 같은 Mutex를 쓰는 작업을 join하기 전에 가드를 왜 놓나요?"
    ??? success "정답과 해설"
        작업은 잠금을 기다리고 호출자는 작업의 종료를 기다릴 수 있습니다. 부모가 가드를 해제하면 작업이 진행할 수 있습니다.

## 한 장 요약

- 같은 상태를 소유하는 핸들은 `Arc`로 복제하고, 갱신은 뮤텍스 가드 안에서 실행합니다.
- 합류 전에 가드를 해제하고, 패닉 이후에는 상태의 불변식을 점검합니다.
- [07강 mpsc 채널](mpsc-channels.md)에서 값을 메시지로 넘기는 흐름을 봅니다.

## 더 읽기

- [표준 라이브러리 · Arc의 스레드 안전성](https://doc.rust-lang.org/std/sync/struct.Arc.html#thread-safety)
- [표준 라이브러리 · Mutex 오염](https://doc.rust-lang.org/std/sync/struct.Mutex.html#poisoning)
- [표준 라이브러리 · Mutex::try_lock](https://doc.rust-lang.org/std/sync/struct.Mutex.html#method.try_lock)
- [표준 라이브러리 · Mutex::clear_poison](https://doc.rust-lang.org/std/sync/struct.Mutex.html#method.clear_poison)
- [표준 라이브러리 · resume_unwind](https://doc.rust-lang.org/std/panic/fn.resume_unwind.html)
