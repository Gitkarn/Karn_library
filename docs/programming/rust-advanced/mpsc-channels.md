# 07. mpsc 채널의 송신과 수신 종료

예상 소요 50분 · 선행 지식 [05강 스레드](threads.md), [06강 Arc·Mutex](arc-and-mutex.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    작업은 복제한 송신자로 값을 보내고, 수신자는 모든 송신자가 사라진 뒤 남은 메시지를 비우고 완료합니다.

## 이번 강의의 목표

- 송신자를 복제하여 둘 이상의 작업에서 한 수신자에게 메시지를 보낸다.
- 버퍼가 빈 상태와 연결이 끝난 상태를 구분한다.
- 송신자 정리와 합류 순서를 설계하고 메시지를 안정된 순서로 출력한다.

## 먼저 예측해 보기

두 작업 스레드가 메시지를 하나씩 보내고 종료합니다. 메인 스레드에 원본 송신자가 남아 있으면, 수신자는 두 메시지를 읽은 뒤에도 왜 다음 메시지를 기다릴까요?

## 이론 1. 여러 송신자에서 한 수신자로

`mpsc`는 여러 생산자와 한 소비자를 뜻합니다. `mpsc::channel()`은 `Sender<T>`와 `Receiver<T>`를 반환하고 `Sender::clone()`으로 만든 핸들도 모두 같은 채널을 사용합니다. `send(value)`가 성공하면 값의 소유권이 채널로 넘어갑니다.

```rust
--8<-- "examples/rust-advanced/mpsc-channels/demo.rs:send"
```

수신자가 먼저 없어지면 `send`는 원래 값을 담은 `SendError<T>`를 반환합니다. 호출자는 이 값으로 실패 원인을 기록하거나 다른 경로로 보낼 수 있습니다.

!!! warning "흔한 오해"
    성공한 `send`는 수신자가 그 값을 처리했다는 확인이 아닙니다. 처리가 끝나야 다음 단계로 갈 수 있다면 별도의 확인 메시지나 결과가 필요합니다.

## 이론 2. 남은 메시지와 연결 종료

수신자 반복자는 메시지가 도착할 때까지 기다리고, 모든 송신자가 해제되고 버퍼가 비면 종료합니다. 예제는 메인 스레드의 원본 송신자를 버리고 두 생산자도 종료시킨 뒤 수신합니다. 먼저 합류할 수 있는 이유는 `channel()`의 송신이 수신 대기 때문에 막히지 않기 때문입니다.

```rust
--8<-- "examples/rust-advanced/mpsc-channels/demo.rs:receive"
```

채널은 큐에 들어간 순서로 전달합니다. 여러 생산자 중 어떤 메시지가 먼저 큐에 들어가는지는 실행에 따라 달라질 수 있어, 고정된 출력이 필요하면 작업 ID로 정렬합니다.

!!! warning "흔한 오해"
    `sync_channel`에는 버퍼 한도가 있습니다. 버퍼가 차면 송신이 수신을 기다리므로 수신을 시작하기 전에 합류하면 교착될 수 있습니다. 그 경우 수신을 진행하면서 생산자가 끝나도록 구성합니다.

## 이론 3. 대기 시간 초과와 연결 끊김

`recv_timeout`의 `Timeout`은 기다린 구간에 받을 메시지가 없었다는 뜻입니다. `Disconnected`는 더 이상 보낼 핸들이 없고 남은 메시지도 없다는 뜻입니다. `try_recv`는 대기 없이 확인할 때 사용하며 `Empty`와 `Disconnected`를 반환할 수 있습니다.

대기 시간이 정해진 작업에서는 `Timeout`이 계속 날 때 무한히 재시도하는 대신 전체 작업의 마감 시각 또는 재시도 횟수를 정합니다. 이 장의 진단에서는 메시지를 더 보낼 작업이 없으므로 대기 시간을 0으로 두고 상태를 바로 구별합니다.

!!! warning "흔한 오해"
    현재 버퍼가 비어 있다는 사실만으로 작업이 끝났다고 판단할 수 없습니다. 살아 있는 송신자가 나중에 값을 보낼 수 있습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-advanced/mpsc-channels/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/mpsc-channels/demo.rs"
```

```text
--8<-- "examples/rust-advanced/mpsc-channels/demo.expected"
```

두 작업이 보낸 값은 도착 순서와 관계없이 각 ID의 오름차순으로 출력합니다. 모르는 메시지 수를 기다리는 대신 송신자들의 수명으로 종료 조건을 정합니다.

### 송신자가 남았을 때 시간 초과 확인하기

버퍼에 들어 있던 7을 먼저 읽은 다음, 원본 송신자를 아직 소유한 상태에서 다음 메시지를 요청합니다. 제한 시간이 0이므로 대기가 길어지지 않고 `Timeout`이 반환됩니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/mpsc-channels/sender_still_alive.rs --out-dir target
./target/sender_still_alive
```

```rust
--8<-- "examples/rust-advanced/mpsc-channels/sender_still_alive.rs"
```

```text
--8<-- "examples/rust-advanced/mpsc-channels/sender_still_alive.main_err"
```

### 원본 송신자를 놓고 버퍼의 마지막 값 읽기

값을 보낸 직후 송신자를 해제합니다. 이미 큐에 있던 7은 계속 읽을 수 있고, 그 다음 수신이 `Disconnected`가 되는지 확인합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/mpsc-channels/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/mpsc-channels/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/mpsc-channels/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/mpsc-channels/practice_starter.rs`를 `target/practice.rs`로 복사합니다. `std::sync::mpsc`와 `std::thread`를 가져오고 각 배치에서 ID와 합계를 한 쌍으로 전송합니다.

```rust
--8<-- "examples/rust-advanced/mpsc-channels/practice_starter.rs"
```

### 1단계 · 배치별 생산자 시작하기

배치의 벡터와 복제한 송신자를 각 작업으로 옮깁니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/mpsc-channels/practice_solution.rs:send"
    ```

    생산자는 합계를 보내고 `send`의 결과를 핸들로 반환합니다.

### 2단계 · 모든 송신 핸들 해제하기

원본 송신자를 버리고 생산자를 합류하여 송신 오류를 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/mpsc-channels/practice_solution.rs:close"
    ```

    `channel()`에서 생산자가 보내는 유한한 개수의 값은 수신자 대기 없이 큐에 들어갑니다. 작업이 끝나면 각 복제본도 사라집니다.

### 3단계 · 남은 메시지를 수집해 정렬하기

수신자를 반복하여 남은 메시지를 얻고 배치 ID가 작은 것부터 표시합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/mpsc-channels/practice_solution.rs:collect"
    ```

    수신 끝을 메시지 개수 대신 채널 연결 종료로 정합니다. 기대 결과는 순서까지 검사합니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/mpsc-channels/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 두 복제 송신자를 써도 수신자는 하나인가요?"
    ??? success "정답과 해설"
        `Sender` 핸들들이 같은 큐에 넣고 이 채널에서 `Receiver` 하나가 읽습니다.

??? question "Q2. send가 Ok이면 수신자의 처리도 완료됐나요?"
    ??? success "정답과 해설"
        메시지를 넘기는 데 성공했다는 뜻입니다. 처리 결과는 별도 메시지나 작업 반환값으로 받아야 합니다.

??? question "Q3. 마지막 송신자를 버리면 큐의 메시지도 없어지나요?"
    ??? success "정답과 해설"
        수신자는 대기 중이던 메시지를 모두 읽을 수 있습니다. 버퍼까지 비어야 연결 종료를 반환합니다.

??? question "Q4. Timeout은 Disconnected와 어떻게 다른가요?"
    ??? success "정답과 해설"
        `Timeout`은 주어진 시간 안에 값이 없었다는 뜻이고 `Disconnected`는 송신 경로가 끝나고 읽을 값도 없다는 뜻입니다.

??? question "Q5. 버퍼 크기가 0인 sync_channel에서도 먼저 join해도 되나요?"
    ??? success "정답과 해설"
        송신자가 수신과 만나야 진행할 수 있으므로 먼저 합류하면 서로를 기다릴 수 있습니다. 수신을 진행하면서 종료를 확인합니다.

## 한 장 요약

- 남아 있는 송신자는 채널의 종료를 늦춥니다. 원본과 모든 복제본을 함께 고려합니다.
- 수신자는 연결이 끝나기 전에 버퍼에 들어온 값을 비웁니다.
- [08강 Atomic 카운터와 메모리 순서](atomics-and-ordering.md)에서는 단일 값의 원자적 갱신과 값 공개를 구분합니다.

## 더 읽기

- [표준 라이브러리 · mpsc](https://doc.rust-lang.org/std/sync/mpsc/index.html)
- [표준 라이브러리 · Receiver::recv_timeout](https://doc.rust-lang.org/std/sync/mpsc/struct.Receiver.html#method.recv_timeout)
- [표준 라이브러리 · Sender::send](https://doc.rust-lang.org/std/sync/mpsc/struct.Sender.html#method.send)
- [표준 라이브러리 · sync_channel](https://doc.rust-lang.org/std/sync/mpsc/fn.sync_channel.html)
