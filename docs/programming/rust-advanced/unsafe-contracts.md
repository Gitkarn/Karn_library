# 12. unsafe 안전 계약과 안전한 API 경계

예상 소요 65분 · 선행 지식 [중급 02강 참조·라이프타임](../rust-intermediate/references-and-lifetimes.md), [심화 01강 메모리 배치·정렬](memory-layout-and-alignment.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    안전한 API는 내부에서 unsafe 연산의 계약을 충족합니다.

## 이번 강의의 목표

- unsafe fn의 호출자 계약과 unsafe 블록의 구현자 책임을 구분한다.
- 범위·초기화·정렬·별칭·수명 조건을 안전한 입력 타입과 검사로 충족한다.
- 실패 입력을 안전하게 거부하고 컴파일 오류를 계약이 유효한 코드로 복구한다.

## 먼저 예측해 보기

길이 4인 슬라이스를 위치 2에서 나누면 왜 양쪽을 따로 변경할 수 있을까요? 위치 5는 언제 거부할까요?

## 이론 1. 계약을 선언하는 곳과 충족하는 곳

`unsafe fn`은 안전한 타입만으로 표현되지 않은 조건을 호출자에게 요구할 수 있습니다. 원시 포인터에서 u32를 읽으려면 정렬, 초기화된 값의 유효 기간, 읽기와 충돌하는 접근의 부재를 보장해야 합니다. `# Safety` 문서에 그 조건을 기록합니다.

`unsafe { … }`를 작성하는 위치에서는 프로그래머가 그 조건을 충족함을 확인합니다. `SAFETY:` 주석에 포인터의 출처, 범위를 보장하는 검사와 빌림의 수명을 적습니다. 에디션 2024에서 `unsafe_op_in_unsafe_fn` 린트는 명시적 블록 없이 unsafe 연산을 수행하면 기본적으로 경고하며, 이 저장소는 경고를 오류로 처리합니다.

!!! warning "흔한 오해"
    unsafe 블록 안에서도 일반 타입과 빌림 규칙은 적용됩니다. 포인터의 실제 유효성은 구현자가 검증합니다.

## 이론 2. 실패 경로와 안전한 인터페이스

예제는 원시 포인터 대신 `&mut [T]`를 받습니다. 이 타입에서 초기화된 원소에 대한 독점 접근과 입력의 유효 기간을 얻습니다. 중간 위치가 길이보다 크면 포인터 산술 전에 None을 돌려줍니다. `mid == len`도 유효하며 오른쪽 슬라이스가 비게 됩니다. 반환 참조의 수명은 함수 시그니처에서 유일한 입력 참조의 수명에 묶입니다.

같은 작업을 하는 안전한 함수 `split_at_mut_checked`가 표준 라이브러리에 있습니다. 예제는 그 경계를 구현하는 연습입니다.

```rust
--8<-- "examples/rust-advanced/unsafe-contracts/demo.rs:contract"
```

!!! warning "흔한 오해"
    범위 검사만으로 임의의 포인터가 할당 안에 있는지, 정렬됐는지, 유효한 값이 들어 있는지 알 수 없습니다. 이 예제는 유효한 슬라이스를 출발점으로 삼습니다.

## 이론 3. 두 가변 슬라이스의 근거

`as_mut_ptr`가 준 시작 포인터와 전체 길이를 사용합니다. 두 원소 범위는 `[0, mid)`와 `[mid, len)`이므로 같은 원소를 공유하지 않습니다. `ptr.add(mid)`가 끝 바로 다음 위치라면 거기서 길이 0의 슬라이스만 만듭니다. 원래 슬라이스로부터 얻은 포인터는 빈 슬라이스나 크기 0 타입에서도 널이 아니고 정렬돼 있습니다. 원소의 크기가 0이면 바이트 범위도 비어 있습니다.

구현은 포인터를 얻은 뒤 원래 참조로 원소에 접근하지 않습니다. 호출부도 두 결과 참조의 사용을 마친 뒤 원래 슬라이스를 다시 사용합니다.

```rust
--8<-- "examples/rust-advanced/unsafe-contracts/demo.rs:boundary"
```

!!! warning "흔한 오해"
    범위 밖 입력은 안전한 거부 경로에서 확인합니다. 금지된 연산은 컴파일 진단에서만 다룹니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
```

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/unsafe-contracts/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/unsafe-contracts/demo.rs"
```

```text
--8<-- "examples/rust-advanced/unsafe-contracts/demo.expected"
```

가운데에서 나눈 두 슬라이스로 각 첫 원소를 독립적으로 바꿉니다. 범위 밖 위치는 None을 반환합니다. 테스트 빌드는 모든 경계 위치와 빈 슬라이스, 크기 0 원소도 다룹니다. SAFETY 주석을 표준 라이브러리의 계약과 대조합니다.

### unsafe fn에서 블록이 빠졌을 때의 진단

원시 포인터를 역참조하는 곳에 명시적 블록을 빠뜨린 코드입니다. 컴파일만 하여 E0133과 린트 이름을 확인합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/unsafe-contracts/missing_unsafe.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/unsafe-contracts/missing_unsafe.rs"
```

```text
--8<-- "examples/rust-advanced/unsafe-contracts/missing_unsafe.compile_fail"
```

### 연산 위치와 호출 위치의 근거를 함께 작성하기

복구 파일의 호출부는 살아 있는 초기화된 u32의 공유 참조에서 포인터를 얻습니다. 구현부는 호출자 계약을 근거로 역참조 한 줄을 감쌉니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/unsafe-contracts/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/unsafe-contracts/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/unsafe-contracts/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/unsafe-contracts/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 복사한 파일에 안전한 교환 함수를 추가하고 SAFETY 근거를 코드 옆에 기록합니다.

```rust
--8<-- "examples/rust-advanced/unsafe-contracts/practice_starter.rs"
```

### 1단계 · 잘못된 인덱스와 중복 인덱스 거부하기

길이 이상의 값이나 같은 인덱스를 받으면 false를 반환하는 swap_distinct를 작성합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/unsafe-contracts/practice_solution.rs:checks"
    ```

    원시 포인터를 계산하기 전에 두 위치의 유효성 및 서로 다른 원소라는 조건을 확보합니다.

### 2단계 · 검사한 두 원소를 교환하기

슬라이스에서 얻은 서로 다른 두 위치를 `ptr::swap_nonoverlapping`에 넘겨 한 원소씩 교환하고 true를 돌려줍니다. 검사와 입력이 보장하는 조건을 SAFETY 주석에 적습니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/unsafe-contracts/practice_solution.rs:swap"
    ```

    두 포인터는 읽고 쓰기에 유효하며, 가변 슬라이스가 독점 접근을 제공합니다. 이 계약을 직접 다루지 않는 코드라면 범위를 검사한 뒤 안전한 슬라이스의 swap을 사용하면 됩니다.

### 3단계 · 성공과 거부 경로 확인하기

양 끝의 원소를 교환합니다. 같은 인덱스와 범위 밖 인덱스는 각각 false를 반환하며 배열이 계속 같은 값인지 확인합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/unsafe-contracts/practice_solution.rs:verify"
    ```

    두 실패 경로는 원시 포인터를 만들기 전에 반환합니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/unsafe-contracts/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. unsafe fn을 선언하면 구현에서 모든 unsafe 연산을 바로 쓸 수 있나요?"
    ??? success "정답과 해설"
        호출자 계약과 연산 위치의 근거는 각각 표시합니다. 에디션 2024에서 명시적 블록을 빠뜨리면 기본 경고가 발생하고 이 수업의 설정에서는 오류가 됩니다.

??? question "Q2. 슬라이스 타입이 제공하는 근거는 무엇인가요?"
    ??? success "정답과 해설"
        초기화된 원소의 범위와 정렬, 유효 수명, 가변 참조에 따른 독점 접근입니다. 분할 위치가 범위 안이라는 조건은 구현이 따로 확인합니다.

??? question "Q3. mid == len이면 오른쪽 길이는 얼마인가요?"
    ??? success "정답과 해설"
        0입니다. 한 칸 뒤 끝 위치의 포인터로 빈 슬라이스를 만듭니다. 빈 결과에도 널이 아닌 정렬된 포인터 조건은 적용됩니다.

??? question "Q4. 교환 실습에서 같은 인덱스를 거부하는 이유는 무엇인가요?"
    ??? success "정답과 해설"
        이 함수는 서로 다른 원소만 교환하기로 정했습니다. 서로 다른 위치를 확인하면 크기가 양수인 원소에서 swap_nonoverlapping에 넘기는 두 바이트 범위가 겹치지 않습니다.

??? question "Q5. 테스트에 통과하면 unsafe 블록의 안전성이 증명되나요?"
    ??? success "정답과 해설"
        테스트는 시도한 입력들의 동작을 검사합니다. 호출 타입과 모든 분기에서 지켜지는 불변조건을 API의 안전 계약과 대조해야 합니다.

## 한 장 요약

- unsafe fn에는 호출자가 만족할 조건을 문서화하고, unsafe 블록에는 적용 가능한 근거를 남깁니다.
- 안전한 인터페이스는 유효한 자료형과 실행 전 검사로 내부 조건을 충족합니다.
- [Rust 심화 학습 경로](index.md#공개-예정)에서 13강 FFI부터 이어지는 예정 강의를 확인할 수 있습니다.

## 더 읽기

- [Rust Reference · unsafe 키워드](https://doc.rust-lang.org/reference/unsafe-keyword.html)
- [Rust Edition Guide · unsafe_op_in_unsafe_fn](https://doc.rust-lang.org/edition-guide/rust-2024/unsafe-op-in-unsafe-fn.html)
- [표준 라이브러리 · from_raw_parts_mut 안전 계약](https://doc.rust-lang.org/std/slice/fn.from_raw_parts_mut.html#safety)
- [표준 라이브러리 · swap_nonoverlapping 안전 계약](https://doc.rust-lang.org/std/ptr/fn.swap_nonoverlapping.html#safety)
- [표준 라이브러리 · split_at_mut_checked](https://doc.rust-lang.org/std/primitive.slice.html#method.split_at_mut_checked)
