# 10. Future·Pin·Waker와 실행기

예상 소요 60분 · 선행 지식 [07강 mpsc 채널](mpsc-channels.md), [09강 async·await](async-and-await.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    실행기는 Future를 고정해 poll하고, Pending이면 알림을 기다렸다가 다시 poll하며, Ready에서 반환합니다.

## 이번 강의의 목표

- Pin과 Unpin이 Future의 이동에 갖는 의미를 설명한다.
- 표준 라이브러리의 Wake와 채널로 작업 알림을 전달한다.
- Pending과 깨우기, 완료 후 폴링 종료를 순서대로 검증한다.

## 먼저 예측해 보기

Future가 처음 폴링될 때 스스로 깨우기 알림을 보내고 곧바로 Pending을 반환합니다. 실행기가 아직 채널에서 받기를 시작하지 않았다면 알림을 읽을 수 있을까요?

## 이론 1. poll과 주소 고정

`Future::poll`의 수신자는 `Pin<&mut Self>`입니다. 어떤 Future는 await에서 중단된 동안 자신의 다른 부분을 참조할 수 있습니다. 그런 값이 고정된 뒤에는 값 자체를 옮기지 않도록 해야 합니다. `pin!(task)`는 지역에서 사용할 고정 핸들을 만들고, `Box::pin(task)`는 힙에 고정합니다. `Unpin`인 대상에는 이 이동 제한이 적용되지 않습니다.

예제의 `YieldOnce`는 bool 하나뿐이라 Unpin입니다. poll에 들어온 첫 차례에는 상태를 바꿔 Pending을 돌려주고 두 번째에는 Ready를 반환합니다. 실행기에서는 임의의 Future를 받아야 하므로 Unpin을 요구하지 않는 `pin!`을 사용합니다.

```rust
--8<-- "examples/rust-advanced/future-pin-and-waker/demo.rs:yield"
```

!!! warning "흔한 오해"
    Pin으로 고정된 대상과 고정 핸들은 구분합니다. 핸들을 옮기는 것 자체는 대상 값을 옮기는 것이 아닙니다.

## 이론 2. 깨우기 알림과 재폴링

`Context`가 빌려주는 `Waker`를 깨우면 실행기가 그 작업을 다시 폴링할 기회를 갖습니다. 실제 자원은 Pending을 반환하기 전에 최신 Waker를 저장하고 준비 상태가 바뀔 때 깨울 수 있습니다. 이미 갖고 있는 Waker와 달라졌다면 새 것으로 교체합니다. 깨우기 후에도 준비 조건에 따라 다시 Pending이 나올 수 있습니다.

`Wake`를 구현한 값을 `Arc`에 넣으면 안전한 변환으로 Waker를 만들 수 있습니다. 채널에는 알림을 하나만 대기시킵니다. 첫 알림이 아직 큐에 있으면 다음 알림을 합칠 수 있고, 실행기가 반환해 수신자가 닫혔다면 더 폴링할 작업이 없습니다.

```rust
--8<-- "examples/rust-advanced/future-pin-and-waker/demo.rs:wake"
```

!!! warning "흔한 오해"
    깨우기는 결과 자체를 넘기거나 호출 시점에 곧바로 poll을 실행하는 동작이 아닙니다. 여기서 전달하는 ()는 다시 확인할 때라는 신호입니다.

## 이론 3. 한 작업을 실행하고 끝내기

실행기는 Future 하나를 먼저 폴링합니다. Pending이면 `recv`에서 알림을 기다립니다. poll 안에서 선행한 알림도 큐에 남으므로 그 다음 recv가 읽을 수 있습니다. 알림을 읽어 폴링하고, Ready를 받으면 즉시 결과를 반환합니다. 알림과 결과의 상태는 분리되어 있으며 poll을 바쁘게 반복하지 않습니다.

이 구현은 호출한 스레드의 한 Future만 구동합니다. 여러 독립 작업의 스케줄링, 타이머, I/O 준비 이벤트는 별도로 구현해야 합니다. Future가 Pending 뒤에 필요한 알림을 보내지 않으면 이 실행기의 recv는 계속 기다리므로, 알림 경로를 실습과 테스트에서 검사합니다.

```rust
--8<-- "examples/rust-advanced/future-pin-and-waker/demo.rs:executor"
```

!!! warning "흔한 오해"
    Ready를 얻은 Future의 또 한 번의 poll에 의존하지 않습니다. Future 구현은 완료 후 다시 폴링될 때 결과를 재사용해야 할 의무가 없습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
```

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/future-pin-and-waker/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/future-pin-and-waker/demo.rs"
```

```text
--8<-- "examples/rust-advanced/future-pin-and-waker/demo.expected"
```

실행 예제의 첫 await는 Pending을 전파합니다. 큐의 신호를 읽고 두 번째 poll에 들어가면 await 뒤의 줄과 최종 값이 출력됩니다. `python scripts/test_examples.py --track rust-advanced`는 테스트 빌드도 실행합니다. 첫 테스트는 중복 알림과 Ready 뒤 남은 알림이 있어도 두 번만 폴링하는지 확인합니다. 두 번째는 처음 Pending을 직접 관찰한 뒤 별도 스레드에서 완료 상태를 기록하고 저장된 Waker를 깨워 Ready까지 진행합니다.

### Unpin 제약 진단 확인하기

이 async 함수가 만든 Future는 Unpin을 구현하지 않습니다. `Pin::new(&mut task)`는 가리키는 대상에 Unpin을 요구하므로 E0277이 발생합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/future-pin-and-waker/unpinned_poll.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/future-pin-and-waker/unpinned_poll.rs"
```

```text
--8<-- "examples/rust-advanced/future-pin-and-waker/unpinned_poll.compile_fail"
```

### pin!으로 고정한 Future 폴링하기

`pin!`을 사용하면 Unpin 제약 없이 지역에서 고정할 수 있습니다. 복구 예제는 바로 준비되는 Future이므로 no-op Waker로 한 번만 폴링합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/future-pin-and-waker/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/future-pin-and-waker/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/future-pin-and-waker/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/future-pin-and-waker/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 시작 파일을 복사한 뒤 채널과 Wake 구현에 필요한 타입을 가져옵니다.

```rust
--8<-- "examples/rust-advanced/future-pin-and-waker/practice_starter.rs"
```

### 1단계 · 채널 알림을 보내는 Wake 만들기

Wake를 구현해 신호 `()`를 보내고 Arc로 Waker를 만듭니다. main에서 이 Waker를 빌리는 Context를 준비합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/future-pin-and-waker/practice_solution.rs:notify"
    ```

    이 실습에서는 한 번만 깨우므로 일반 채널을 사용합니다. 해답의 try_recv로 알림의 유무를 즉시 비교합니다.

### 2단계 · Pending을 반환하는 Future 폴링하기

완료 여부는 Cell에 둡니다. 아직 완료되지 않았으면 Context의 Waker를 복제해 저장하고 Pending을 반환합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/future-pin-and-waker/practice_solution.rs:pending"
    ```

    첫 poll 이후 채널이 Empty인지 확인하면 등록과 알림이 서로 다른 단계임을 관찰할 수 있습니다.

### 3단계 · 준비 상태를 바꾸고 깨우기

완료 상태를 먼저 기록하고 저장한 Waker를 깨웁니다. 알림을 수신한 뒤 결과가 Ready(21)인지 확인하고 종료합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/future-pin-and-waker/practice_solution.rs:finish"
    ```

    실습에서는 main이 이벤트 공급자와 실행기의 동작을 순서대로 수행하므로 sleep이나 실행 타이밍에 의존하지 않습니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/future-pin-and-waker/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. Pin<&mut F>에 담긴 핸들을 이동해도 되나요?"
    ??? success "정답과 해설"
        핸들의 이동으로 가리키는 F가 이동하지는 않습니다. 주소에 의존하는 F를 고정한 뒤에는 그 값 자체를 옮기면 안 됩니다.

??? question "Q2. Pending을 반환할 때 왜 최신 Waker가 필요한가요?"
    ??? success "정답과 해설"
        연산이 준비됐을 때 현재 작업을 다시 폴링하도록 깨워야 합니다. 다른 Context에서 재폴링될 수 있으므로 현재 Waker를 사용합니다.

??? question "Q3. poll 안에서 보낸 알림은 recv 전에 사라지나요?"
    ??? success "정답과 해설"
        이 실행기의 채널에는 신호가 버퍼링됩니다. 새 신호가 큐에 들어갔거나, 꽉 찼다면 앞서 보낸 신호가 이미 대기 중입니다.

??? question "Q4. 깨우기 알림 하나마다 Ready가 나오나요?"
    ??? success "정답과 해설"
        알림 하나는 재폴링 기회를 나타냅니다. 준비 조건이 여전히 충족되지 않았다면 Future는 다시 Pending을 반환할 수 있습니다.

??? question "Q5. Ready 뒤에도 채널에 신호가 있으면 계속 폴링하나요?"
    ??? success "정답과 해설"
        실행기는 Ready의 결과를 반환합니다. 테스트는 마지막 poll에서 추가 신호를 보내도 다시 폴링하지 않는지 확인합니다.

## 한 장 요약

- Pin으로 Future를 고정해 poll 호출의 수신자를 준비합니다.
- Pending이면 깨우기 신호를 기다리고 Ready이면 결과를 반환합니다.
- [11강 macro_rules! 위생과 평가 횟수](macro-rules.md)에서 소스 확장과 실행을 구분합니다.

## 더 읽기

- [표준 라이브러리 · Future](https://doc.rust-lang.org/std/future/trait.Future.html)
- [표준 라이브러리 · Pin](https://doc.rust-lang.org/std/pin/index.html)
- [표준 라이브러리 · Wake](https://doc.rust-lang.org/std/task/trait.Wake.html)
- [표준 라이브러리 · Waker](https://doc.rust-lang.org/std/task/struct.Waker.html)
- [표준 라이브러리 · SyncSender::try_send](https://doc.rust-lang.org/std/sync/mpsc/struct.SyncSender.html#method.try_send)
