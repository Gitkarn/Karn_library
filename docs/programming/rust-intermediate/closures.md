# 07. 클로저

예상 소요 45분 · 선행 지식 [01강 소유권·이동 심화](ownership-and-partial-moves.md), [02강 참조·라이프타임](references-and-lifetimes.md), [05강 Trait Bound·where](trait-bounds-and-where.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    캡처는 클로저가 바깥 값을 가져오는 방식입니다. `Fn`, `FnMut`, `FnOnce`는 클로저를 호출할 때 어떤 접근이 필요한지 나타냅니다.

## 이번 강의의 목표

- 공유 빌림, 가변 빌림, 소유권 캡처를 구분한다.
- 호출하는 코드가 공유 참조, 가변 참조, 소유권 중 무엇을 요구하는지 바운드로 나타낸다.
- `move`로 소유한 값을 읽는 클로저와 그 값을 호출 결과로 이동시키는 클로저를 비교한다.

## 먼저 예측해 보기

두 클로저가 각각 `String`을 소유합니다. `move || label.len()`은 길이를 반환하고 `move || label`은 문자열 자체를 반환합니다. 첫 호출 뒤 각 클로저 안에 문자열이 남아 있을까요?

## 이론 1. 바깥 값을 빌려 읽고 갱신하기

클로저는 `|인자| 본문`으로 적고, 인자가 없으면 `||`를 씁니다. 본문에서 바깥 변수를 쓰면 그 변수를 캡처합니다.

컴파일러는 본문에 맞춰 `read`에 공유 빌림, `update`에 가변 빌림을 사용합니다.

```rust
--8<-- "examples/rust-intermediate/closures/demo.rs:borrow"
```

| 캡처 방식 | 작업 대기열에서 하는 일 | 바깥 값에 미치는 영향 |
|---|---|---|
| 공유 빌림 | `jobs[0].label.len()`으로 길이를 읽는다. | 소유권이 바깥에 남고 공유 참조로 다시 읽을 수 있다. |
| 가변 빌림 | `jobs[0].minutes += 1`로 값을 바꾼다. | 소유권이 바깥에 남고, 해당 가변 빌림이 끝난 뒤 바뀐 값을 읽을 수 있다. |
| 값으로 캡처 | `move || jobs`로 `Vec<Job>`을 클로저에 옮긴다. | `Vec<Job>`은 `Copy`가 아니므로 생성 뒤 원래 바인딩에서 쓸 수 없다. |

!!! warning "흔한 오해"
    `mut update`는 클로저를 가변으로 빌려 호출하기 위해, `mut jobs`는 목록을 수정하기 위해 필요합니다.

## 이론 2. 호출자가 필요한 바운드 고르기

| 바운드 | 호출에 필요한 접근 | 가능한 사용 |
|---|---|---|
| `Fn` | 클로저의 공유 참조 `&self` | 공유 참조로 반복 호출한다. |
| `FnMut` | 클로저의 가변 참조 `&mut self` | 가변 참조로 반복 호출한다. |
| `FnOnce` | 클로저 값 `self` | 값 하나를 넘겨 한 번 호출한다. |

```rust
--8<-- "examples/rust-intermediate/closures/demo.rs:bounds"
```

`Fn`이면 `FnMut`과 `FnOnce`도 구현합니다. 모든 클로저가 `FnOnce`를 구현하므로 한 번만 호출하는 함수에 이 바운드를 씁니다.

!!! warning "흔한 오해"
    `FnMut` 클로저를 값으로 받은 함수는 `mut run`으로 선언하고 가변으로 빌려 호출합니다.

## 이론 3. move 캡처와 호출 시 이동 구분하기

`move`는 생성할 때 캡처한 값을 클로저 안으로 옮깁니다. `Copy` 타입이면 복사합니다.

```rust
--8<-- "examples/rust-intermediate/closures/demo.rs:move"
```

`read_owned`는 소유한 문자열을 `len()`으로 읽기만 하므로 `Fn`입니다. `take_jobs`는 첫 호출에서 목록을 반환해 클로저 밖으로 옮기므로 `FnOnce`만 구현합니다. `|| jobs`도 목록을 값으로 반환하므로 소유권을 캡처합니다.

!!! warning "흔한 오해"
    `read_twice(read_owned)`는 클로저 자체를 넘겨받고, 내부에서 공유 참조로 두 번 호출합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/closures/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/closures/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/closures/demo.expected"
```

### 컴파일 실패 확인하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/closures/mutating_as_fn.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/closures/call_after_consuming.rs --out-dir target
```

첫 파일은 캡처한 `minutes`를 수정하는 클로저를 `Fn` 바운드에 넘깁니다.

```rust
--8<-- "examples/rust-intermediate/closures/mutating_as_fn.rs"
```

```text
error[E0525]: expected a closure that implements the `Fn` trait, but this closure only implements `FnMut`
```

두 번째 파일은 첫 호출에서 소유한 `String`을 반환한 클로저를 다시 호출합니다.

```rust
--8<-- "examples/rust-intermediate/closures/call_after_consuming.rs"
```

```text
error[E0382]: use of moved value: `take_label`
```

복구 파일은 반복 호출 함수에 `FnMut`을 선언합니다. 문자열을 넘기는 클로저는 한 번 호출하고, 반환된 문자열을 반복해서 읽습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/closures/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/closures/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/closures/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/closures/practice_starter.rs`를 `target/practice.rs`로 복사하고, 첫 출력문을 세 단계의 호출로 바꿉니다.

```rust
--8<-- "examples/rust-intermediate/closures/practice_starter.rs"
```

### 1단계 · 작업 이름을 빌려 두 번 읽기

`label`을 빌리는 클로저를 `twice`에 넘겨 길이 `(6, 6)`을 출력합니다. 호출 뒤 `label`을 다시 출력합니다. 2단계에서도 쓸 수 있도록 `twice`에 `FnMut` 바운드를 붙입니다.

??? success "1단계 답안"
    ```rust
    fn twice<F: FnMut() -> T, T>(mut run: F) -> (T, T) {
        (run(), run())
    }
    ```

    ```rust
    --8<-- "examples/rust-intermediate/closures/practice_solution.rs:read"
    ```

    읽기 클로저는 `Fn`을 구현하므로 `FnMut` 바운드도 충족합니다.

### 2단계 · 소요 시간을 두 번 갱신하기

`minutes`를 `mut`로 선언하고, 호출할 때마다 2분을 더하고 갱신된 값을 돌려주는 클로저를 `twice`에 넘깁니다. `(4, 6)`을 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/closures/practice_solution.rs:update"
    ```

    두 호출이 같은 `minutes`를 가변 빌림으로 갱신합니다.

### 3단계 · 티켓을 소유권째 넘기기

`move`로 `ticket`을 캡처하고 소유한 `String`을 반환합니다. `once`를 정의해 한 번 호출하고 `ticket: nightly`를 출력합니다.

??? success "3단계 답안"
    ```rust
    fn once<F: FnOnce() -> T, T>(run: F) -> T {
        run()
    }
    ```

    ```rust
    --8<-- "examples/rust-intermediate/closures/practice_solution.rs:finish"
    ```

    `once`가 클로저를 소비해 문자열의 소유권을 호출자에게 넘깁니다.

편집본의 소유권 오류를 `rustc --edition 2024 -D warnings target/practice.rs --out-dir target`으로 확인하고 `./target/practice`를 실행합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/closures/practice_solution.rs --out-dir target
./target/practice_solution
```

```text
--8<-- "examples/rust-intermediate/closures/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 클로저가 바깥 String의 길이만 읽으면 어떻게 캡처하나요?"
    클로저 식에 `move`가 없습니다.

    ??? success "정답과 해설"
        공유 빌림으로 캡처합니다. 원래 바인딩이 문자열의 소유권을 유지합니다.

??? question "Q2. 캡처한 minutes를 늘리는 클로저를 두 번 호출하려면 어떤 바운드가 필요한가요?"
    호출마다 같은 숫자를 바꿉니다.

    ??? success "정답과 해설"
        `FnMut` 바운드를 선언합니다. 호출에는 클로저에 대한 가변 접근이 필요합니다.

??? question "Q3. move로 String을 소유한 클로저가 길이만 반환하면 두 번 호출할 수 있나요?"
    `len()`을 호출한 뒤 문자열이 어디에 남는지 확인합니다.

    ??? success "정답과 해설"
        가능합니다. `String`은 클로저 안에 남고 두 호출이 공유 참조로 길이를 읽습니다.

??? question "Q4. move로 Vec을 가져온 뒤 호출마다 원소를 추가하는 클로저는 어떤 조건을 충족하나요?"
    클로저가 벡터를 소유하고 본문에서는 `push`를 실행합니다.

    ??? success "정답과 해설"
        `FnMut`과 `FnOnce`를 충족합니다. `push`에는 가변 빌림이 필요하고 벡터는 각 호출 뒤에도 클로저에 남습니다.

??? question "Q5. 첫 호출에서 String을 반환한 클로저를 다시 호출하면 어떻게 되나요?"
    `move || label`에서 `label`은 `String`입니다.

    ??? success "정답과 해설"
        두 번째 호출에서 E0382가 발생합니다. 첫 호출이 클로저를 소비하므로 반환된 문자열을 변수에 받아 이후 작업에 씁니다.

## 한 장 요약

- 클로저 본문에서 외부 값을 읽고, 바꾸고, 옮길 때 필요한 캡처가 달라집니다.
- `Fn`은 공유 접근, `FnMut`은 가변 접근, `FnOnce`는 클로저 값의 소유권으로 호출합니다.
- `move`는 생성 시 캡처를 정합니다. 반복 호출 여부는 캡처를 사용하는 본문에서 판단합니다.
- [08강 Iterator](iterators.md)에서 이 작업 대기열을 순회하고 클로저로 필터링합니다.

## 더 읽기

- [The Rust Programming Language · 클로저와 환경 캡처](https://doc.rust-lang.org/book/ch13-01-closures.html)
- [Rust Reference · 캡처 방식과 호출 트레이트](https://doc.rust-lang.org/reference/types/closure.html)
- [표준 라이브러리 · Fn](https://doc.rust-lang.org/std/ops/trait.Fn.html)
- [표준 라이브러리 · FnMut](https://doc.rust-lang.org/std/ops/trait.FnMut.html)
- [표준 라이브러리 · FnOnce](https://doc.rust-lang.org/std/ops/trait.FnOnce.html)
