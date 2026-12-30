# 08. Atomic 카운터와 메모리 순서

예상 소요 55분 · 선행 지식 [05강 스레드](threads.md), [06강 Arc·Mutex](arc-and-mutex.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    카운터 자체는 `Relaxed`로 갱신하고 다른 데이터를 준비했다는 신호에는 `Release` 저장과 `Acquire` 읽기를 짝지어 사용합니다.

## 이번 강의의 목표

- `AtomicUsize::fetch_add`로 갱신을 잃지 않는 단일 카운터를 만든다.
- `join`으로 모은 최종 집계와 실행 중에 공개하는 데이터의 조건을 구분한다.
- 올바른 load·store 순서를 고르고 반복 검사로 검증할 수 있는 범위를 설명한다.

## 먼저 예측해 보기

두 작업이 한 카운터를 원자적으로 증가시킵니다. 합류 뒤에 총합만 읽는 경우와 준비 플래그가 참일 때 별도 데이터를 읽는 경우에 같은 순서를 적용해도 될까요?

## 이론 1. 단일 카운터에는 Relaxed

`fetch_add`는 값을 읽고 더한 뒤 쓰는 과정 전체를 한 원자적 연산으로 수행하고 이전 값을 반환합니다. 작업들을 스코프에서 자동 합류한 뒤 최종값을 읽습니다. 이 집계에서는 카운터 외의 데이터를 관찰해야 할 약속이 없으므로 `Relaxed`로 충분합니다.

```rust
--8<-- "examples/rust-advanced/atomics-and-ordering/demo.rs:counter"
```

별도의 `load`와 `store`는 각각 원자적이어도 두 연산 사이에 다른 작업이 끼어들 수 있습니다. 두 작업이 같은 값에서 계산을 시작하면 덧셈 하나를 잃습니다.

!!! warning "흔한 오해"
    `Relaxed`도 해당 원자 값에 대해서는 원자성을 보장합니다. 다른 데이터의 작성 순서를 이 카운터로 알릴 수는 없습니다.

## 이론 2. 데이터 공개에는 Release와 Acquire

생산자는 데이터 42를 기록한 다음 같은 플래그에 `Release`로 `true`를 씁니다. 소비자가 `Acquire`로 그 `true`를 읽으면, Release 이전의 데이터 쓰기가 Acquire 이후의 읽기보다 앞선다는 관계를 얻습니다. 예제는 플래그와 데이터 모두 안전한 원자 타입입니다.

```rust
--8<-- "examples/rust-advanced/atomics-and-ordering/demo.rs:publication"
```

합류 전에 한 번만 확인합니다. 아직 `false`면 기다리는 반복문 대신 생산자의 유한한 작업을 합류하고 최종값을 확인합니다. 합류 이후 확인은 스케줄에 독립적이며, 합류 자체의 동기화도 적용됩니다.

!!! warning "흔한 오해"
    `Acquire`를 수행했다는 사실만으로 원하는 값이 준비되지 않습니다. 이 예에서는 해당 Release 저장의 `true`를 실제로 읽어야 합류 전 데이터 읽기의 근거가 됩니다.

## 이론 3. 연산별로 허용되는 순서 고르기

`load`에는 `Relaxed`, `Acquire`, `SeqCst`를, `store`에는 `Relaxed`, `Release`, `SeqCst`를 사용할 수 있습니다. 읽기와 쓰기를 함께 수행하는 `fetch_add` 같은 연산에는 `AcqRel`도 적용할 수 있습니다. 여러 단계나 여러 값에 걸친 불변식을 유지하려면 [06강의 Mutex](arc-and-mutex.md) 같은 수단을 고려합니다.

이 예제에서 `Relaxed` 데이터 쓰기가 소비자에게 보이는 근거는 플래그로 만든 동기화입니다. 여러 번 실행해도 특정 하드웨어에서 관찰되지 않은 순서 문제까지 증명할 수 없으므로 `Ordering`의 문서상 보장으로 판단합니다.

!!! warning "흔한 오해"
    `fetch_add`는 범위를 넘으면 순환합니다. 이 장에서는 횟수가 작은 입력으로 고정되어 있고 일반 카운터는 최대치에 도달했을 때 어떻게 처리할지 정해야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-advanced/atomics-and-ordering/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/atomics-and-ordering/demo.rs"
```

```text
--8<-- "examples/rust-advanced/atomics-and-ordering/demo.expected"
```

각 작업 100회씩 네 작업의 증가량을 더합니다. 플래그 확인이 합류 전에 성공했는지 출력에 담지 않으므로 실행 순서가 달라도 최종 집계와 공개값은 같습니다.

### load에 Release를 넣으면 생기는 진단 보기

`Release`는 저장하는 쪽의 순서입니다. `load`에 직접 지정한 상수는 기본 거부 린트 `invalid_atomic_ordering`에 걸립니다. 컴파일러가 값을 미리 검사하지 못하는 호출에서도 `load`에 허용되지 않는 순서를 주면 패닉합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/atomics-and-ordering/release_load.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/atomics-and-ordering/release_load.rs"
```

```text
--8<-- "examples/rust-advanced/atomics-and-ordering/release_load.compile_fail"
```

### 쓰기와 읽기에 각각 맞는 순서 적용하기

쓰기 작업이 데이터 값을 준비한 뒤 플래그에 `Release`로 저장합니다. 읽는 쪽은 플래그를 `Acquire`로 검사하고, 합류 전 확인에서 참을 읽었으면 값을 바로 검증합니다. 최종 출력은 생산자가 끝난 뒤에 합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/atomics-and-ordering/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/atomics-and-ordering/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/atomics-and-ordering/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/atomics-and-ordering/practice_starter.rs`를 `target/practice.rs`로 복사합니다. `std::sync::atomic::{AtomicBool, AtomicUsize, Ordering}`과 `std::thread`를 추가하고 배치 크기를 합친 뒤 별도 보고값으로 공개합니다.

```rust
--8<-- "examples/rust-advanced/atomics-and-ordering/practice_starter.rs"
```

### 1단계 · 배치 크기를 원자적으로 합산하기

각 작업에서 배치 크기를 `Relaxed`로 더하고 합류 후 총합이 10인지 확인합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/atomics-and-ordering/practice_solution.rs:count"
    ```

    반환하는 이전 값에는 의존하지 않습니다. 스코프 반환 전에 작업들이 완료되어 최종 총합을 읽을 수 있습니다.

### 2단계 · 보고값을 공개하는 클로저 만들기

보고값에는 총합의 두 배를 저장합니다. 준비 상태는 별도 플래그에 기록합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/atomics-and-ordering/practice_solution.rs:publish"
    ```

    보고값 쓰기를 먼저 실행하고 준비 플래그에 `Release`로 저장합니다.

### 3단계 · Acquire로 한 번 확인한 뒤 합류하기

작업을 시작하고 플래그가 참이면 보고값을 검사합니다. 합류한 후에는 실행 순서에 관계없이 최종 상태를 검증합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/atomics-and-ordering/practice_solution.rs:read"
    ```

    반복 대기 없이 값을 볼 수 있는 분기를 한 번 확인합니다. 아직 준비 전이어도 유한한 작업을 합류하고 같은 결과를 출력합니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/atomics-and-ordering/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. Relaxed fetch_add는 동시 증가에서 원자적인가요?"
    ??? success "정답과 해설"
        읽기와 갱신 전체가 한 원자 연산이므로 따로 `load`와 `store`를 하는 방식에서 발생하는 갱신 손실을 피할 수 있습니다.

??? question "Q2. 작업을 합류한 뒤 단일 카운터를 Relaxed로 읽는 이유는 무엇인가요?"
    ??? success "정답과 해설"
        합류가 작업의 종료와 실행 순서를 보장합니다. 카운터는 별도 데이터를 공개한다는 신호로 쓰이지 않습니다.

??? question "Q3. Acquire가 false를 읽어도 데이터 공개를 보장하나요?"
    ??? success "정답과 해설"
        이 공개 프로토콜에서는 같은 플래그에 Release로 저장한 `true`를 읽어야 이전 데이터 쓰기와 순서가 연결됩니다.

??? question "Q4. load에 Release를 사용할 수 있나요?"
    ??? success "정답과 해설"
        `load`에는 `Relaxed`, `Acquire`, `SeqCst`만 허용됩니다. Release는 저장 쪽에 적용합니다.

??? question "Q5. 반복 실행에서 결과가 늘 같으면 Relaxed로 공개해도 되나요?"
    ??? success "정답과 해설"
        특정 실행에서 확인한 결과만으로 메모리 순서의 보장을 판단할 수 없습니다. 표준 문서에 명시된 Acquire와 Release의 동기화 조건을 사용합니다.

## 한 장 요약

- 단일 카운터의 합산은 원자적 갱신과 합류 이후의 최종 읽기로 표현합니다.
- 다른 데이터를 공개할 때는 같은 플래그에 Release로 저장한 값을 Acquire가 읽는지 확인합니다.
- [09강 async·await와 지연 실행](async-and-await.md)에서 Future를 만들고 첫 poll로 실행을 시작합니다.

## 더 읽기

- [표준 라이브러리 · Ordering](https://doc.rust-lang.org/std/sync/atomic/enum.Ordering.html)
- [표준 라이브러리 1.100.1 · AtomicUsize::fetch_add](https://doc.rust-lang.org/1.100.1/std/sync/atomic/struct.Atomic.html#method.fetch_add-9)
- [표준 라이브러리 1.100.1 · AtomicBool::load](https://doc.rust-lang.org/1.100.1/std/sync/atomic/struct.Atomic.html#method.load)
- [표준 라이브러리 · JoinHandle::join](https://doc.rust-lang.org/std/thread/struct.JoinHandle.html#method.join)
