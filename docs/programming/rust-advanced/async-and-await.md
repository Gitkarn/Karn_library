# 09. async·await와 지연 실행

예상 소요 45분 · 선행 지식 [중급 07강 클로저](../rust-intermediate/closures.md), [심화 03강 Cell·RefCell](cell-and-refcell.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    `async fn` 호출은 Future를 만들고, 실행기가 Future를 폴링할 때 함수 본문이 실행됩니다.

## 이번 강의의 목표

- 함수 호출 인수의 평가와 async 함수 본문의 시작 시점을 구분한다.
- 준비된 연산을 await하고 호출 전후의 횟수와 결과를 검사한다.
- 비동기 문맥 밖의 await 오류를 재현하고 동기 진입점에서 Future를 구동한다.

## 먼저 예측해 보기

계산 함수 본문에 카운터 증가를 넣은 뒤 호출한 결과를 바로 버립니다. 호출의 실인자를 만드는 식과 계산 함수의 본문 가운데 어느 쪽이 실행될까요?

## 이론 1. 호출과 본문 실행

동기 함수의 호출자는 본문이 실행된 뒤 반환값을 받습니다. `async fn subtotal(...) -> u32`는 호출할 때 Future를 반환하며, 선언의 `u32`는 그 Future가 완료될 때 내놓는 값의 타입입니다. Future를 만들고 폴링하지 않은 채 버리면 그 호출의 본문은 한 번도 시작하지 않습니다.

호출 인수의 식은 호출할 때 평가됩니다. 예를 들어 `subtotal(next_units(), &polled)`에서는 `next_units()`가 먼저 실행되고, 그 결과를 받아 만든 Future가 나중에 폴링될 때 `subtotal` 본문이 진행합니다.

```rust
--8<-- "examples/rust-advanced/async-and-await/demo.rs:body"
```

!!! warning "흔한 오해"
    호출 자체가 새 스레드를 시작하거나 작업을 실행기에 등록하지는 않습니다. 이 예제는 동기 main에서 직접 poll을 호출합니다.

## 이론 2. await와 중단 지점

`.await`는 대상 연산을 Future로 바꾸고 폴링한 결과가 준비됐으면 값을 꺼냅니다. 내부 Future가 `Pending`이면 바깥 Future도 이번 poll에서 멈추고, 이후 다시 폴링되면 해당 지점에서 내부 연산의 완료를 확인합니다. 예제의 `subtotal`에는 기다릴 연산이 없으므로 한 번의 폴링에서 준비되고, `invoice`는 바로 5를 더합니다.

비동기 블록은 캡처한 값을 단계 사이에 보관할 수 있습니다. `async` 블록에서 지역 변수를 빌렸다면 그 Future를 쓰는 동안 참조가 유효해야 합니다. 소유권을 Future로 넘겨야 하는 경우에는 `async move`를 검토합니다.

```rust
--8<-- "examples/rust-advanced/async-and-await/demo.rs:lazy"
```

!!! warning "흔한 오해"
    await마다 반드시 양보하는 것은 아닙니다. 이미 Ready인 경우 같은 poll에서 다음 줄을 실행합니다. 길게 도는 CPU 계산이나 동기 블로킹 호출도 자동으로 양보하지 않습니다.

## 이론 3. 동기 진입점에서 확인하기

직접 폴링하려면 Future를 고정하고 Context를 구성합니다. 여기서는 모든 하위 연산이 즉시 완료된다는 걸 알고 있으므로 아무 동작도 하지 않는 `Waker::noop()`으로 한 번만 확인합니다. 실습의 `assert_eq!`는 예상과 달리 대기 상태가 나오면 즉시 실패합니다.

실제 대기 연산은 완료 알림을 받아 나중에 다시 폴링해야 합니다. 그때 필요한 실행기와 Waker의 역할을 다음 강의에서 직접 구현합니다.

!!! warning "흔한 오해"
    no-op Waker로 Pending을 반복 폴링하면 작업의 깨우기 계약을 확인할 수 없습니다. 기다리는 Future에 필요한 알림을 제공하는 실행기가 있어야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
```

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/async-and-await/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/async-and-await/demo.rs"
```

```text
--8<-- "examples/rust-advanced/async-and-await/demo.expected"
```

`invoice`를 두 번 만들지만 한 번만 폴링합니다. 출력 첫 줄에서는 호출만으로 카운터가 증가하지 않음을 확인합니다. 두 번째 줄에서 하위 Future의 본문이 한 번 실행되고 최종 값 35가 준비된 것을 확인합니다.

### 동기 main의 await 진단 재현하기

동기 `main` 안에서 직접 `.await`를 쓰면 E0728이 발생합니다. 아래 명령은 컴파일 진단만 확인합니다. 기대 진단은 핵심 문구만 기록합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/async-and-await/await_outside_async.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/async-and-await/await_outside_async.rs"
```

```text
--8<-- "examples/rust-advanced/async-and-await/await_outside_async.compile_fail"
```

### async 블록을 동기 코드에서 구동하기

await를 async 블록 안으로 옮기고 `main`에서 고정한 뒤 폴링합니다. 내부의 `ready(35)`는 즉시 완료하므로 한 번의 poll로 값을 얻습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/async-and-await/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/async-and-await/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/async-and-await/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/async-and-await/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 시작 파일을 복사한 뒤 Cell과 Future의 폴링에 필요한 항목을 가져옵니다.

```rust
--8<-- "examples/rust-advanced/async-and-await/practice_starter.rs"
```

### 1단계 · 호출을 기록하는 줄 금액 작성하기

상품 단가와 수량을 곱하는 async 함수를 만들고, 본문에서 Cell 카운터를 1 증가시킵니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/async-and-await/practice_solution.rs:line"
    ```

    카운터 갱신을 본문 첫 줄에 둡니다. 이 값으로 본문이 몇 번 실행됐는지 확인합니다.

### 2단계 · 장바구니 Future를 만들고 고정하기

단가 4에 수량 3, 단가 9에 수량 2인 두 줄을 순서대로 await합니다. 블록을 만든 직후에는 카운터가 0인지 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/async-and-await/practice_solution.rs:build"
    ```

    각 await에서 얻는 값은 줄별 금액입니다. 둘의 합이 장바구니 Future의 Output이 됩니다.

### 3단계 · 한 번 폴링하고 값 확인하기

동기 main에서 Context를 만들어 한 번 폴링합니다. 합계 30과 카운터 2를 각각 단언합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/async-and-await/practice_solution.rs:poll"
    ```

    두 하위 Future 모두 곧바로 준비되므로 이 예제는 첫 poll에서 완주합니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/async-and-await/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. Future를 만든 직후 본문은 몇 번 실행됐나요?"
    ??? success "정답과 해설"
        0번입니다. 첫 poll이 본문 실행을 시작하며, 실행 전에 drop한 Future는 본문을 실행하지 않습니다.

??? question "Q2. 인수에 next_units()를 쓰면 실행도 지연되나요?"
    ??? success "정답과 해설"
        인수 식의 일반 평가 규칙을 따르므로 호출할 때 실행됩니다. 계산 자체를 지연하려면 그 호출을 async 본문 안에 둡니다.

??? question "Q3. await 뒤의 코드는 언제 실행되나요?"
    ??? success "정답과 해설"
        기다리는 값이 Ready로 반환되면 이어서 실행됩니다. Pending이면 바깥 Future가 멈추고 이후 poll에서 다시 진행할 기회를 얻습니다.

??? question "Q4. 동기 main에서 E0728이 뜨면 어디를 바꾸나요?"
    ??? success "정답과 해설"
        await는 비동기 문맥 안에 둡니다. 동기 진입점은 그 Future를 폴링하거나 실행기에 넘겨 실제 실행을 시작합니다.

??? question "Q5. async 블록 두 개를 만들면 동시에 작업하나요?"
    ??? success "정답과 해설"
        생성만으로 두 본문 모두 실행되지 않습니다. 두 연산을 겹쳐 진행하려면 각각이 폴링되고 대기 중 알림을 받을 방식이 필요합니다.

## 한 장 요약

- 호출 인수는 호출 시점에 평가되고 async 본문은 첫 poll에서 실행을 시작합니다.
- await는 Ready에서 값을 얻고 Pending에서는 바깥 Future가 중단되게 합니다.
- [10강 Future·Pin·Waker와 실행기](future-pin-and-waker.md)에서 Pending 이후의 실행을 연결합니다.

## 더 읽기

- [Rust Reference · async functions](https://doc.rust-lang.org/reference/items/functions.html#async-functions)
- [Rust Reference · await expressions](https://doc.rust-lang.org/reference/expressions/await-expr.html)
- [표준 라이브러리 · Future::poll](https://doc.rust-lang.org/std/future/trait.Future.html#tymethod.poll)
- [표준 라이브러리 · Waker::noop](https://doc.rust-lang.org/std/task/struct.Waker.html#method.noop)
