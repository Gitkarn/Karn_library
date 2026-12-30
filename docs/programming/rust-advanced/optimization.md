# 14. 결과를 유지하는 최적화와 측정

예상 소요 55분 · 선행 지식 [중급 08강 Iterator](../rust-intermediate/iterators.md), [중급 09강 컬렉션 성능](../rust-intermediate/collection-performance.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    같은 입력에서 결과가 일치함을 먼저 검증하고, 릴리스 빌드에서 여러 차례 측정해 비용을 비교합니다.

## 이번 강의의 목표

- 중간 컬렉션을 만드는 단계형 구현과 한 번에 집계하는 구현을 비교한다.
- 같은 입력, 최적화 수준, 측정 구간에서 두 구현의 표본을 모은다.
- 실행 시간 대신 결과와 출력 형식을 자동 검사한다.

## 먼저 예측해 보기

정수 슬라이스에서 짝수만 골라 더합니다. 두 구현이 같은 수를 읽을 때 중간 벡터를 없애면 어떤 작업이 줄어들까요? 한 번의 측정에서 순서가 뒤집히면 무엇부터 점검할까요?

## 이론 1. 임시 컬렉션이 수행하는 일

단계형 구현은 짝수를 Vec에 적재하고 그 벡터를 순회하여 합계를 냅니다. 이때 원소를 쓰는 메모리와 벡터 저장 공간이 필요합니다. 결합형 구현은 같은 조건으로 걸러 합계에 바로 누적합니다. 최종 결과만 필요한 호출에서는 중간 컬렉션을 제거할 수 있습니다.

두 구현 모두 덧셈 전에 각 u32를 u64로 바꿉니다. 예제 입력 크기에서는 합이 u64에 들어갑니다. 큰 정수 두 개를 사용하는 퀴즈는 u32로 먼저 더한 뒤 u64로 바꾸는 실수를 찾습니다. 빈 입력은 합 0으로 정의하고, 홀수와 중복 짝수를 섞은 입력에서도 같은 결과가 나오는지 확인합니다.

```rust
--8<-- "examples/rust-advanced/optimization/support/sum.rs:variants"
```

!!! warning "흔한 오해"
    소스 단계에서 제거한 작업은 성능의 가설입니다. 컴파일러 최적화와 입력 분포에 따라 실제 차이를 실측해야 합니다.

## 이론 2. 측정 구간을 일정하게 유지하기

데이터 준비와 결과 검증을 시간 구간 밖에 둡니다. 측정 시작 뒤에는 동일한 슬라이스를 넘기고 결과를 받은 시점에 경과 시간을 읽습니다. `black_box`는 입력과 결과를 컴파일러가 지나치게 쉽게 추론해 연산을 생략하는 일을 줄이는 힌트입니다.

이 강의의 명령은 `rustc -C opt-level=3`으로 양쪽 구현을 함께 빌드합니다. Cargo 프로젝트에서는 `cargo run --release` 같은 방식으로 릴리스 프로필을 선택할 수 있습니다. 디버그 빌드의 숫자는 코드를 탐색하는 데만 사용하고, 두 구현의 비교에는 같은 컴파일러와 설정으로 만든 실행 파일을 사용합니다.

```rust
--8<-- "examples/rust-advanced/optimization/demo.rs:sample"
```

!!! warning "흔한 오해"
    black_box는 최선 노력의 힌트입니다. 모든 최적화를 막는다고 가정하면 측정의 의미를 잘못 해석하게 됩니다.

## 이론 3. 반복 측정과 판정 기준

두 구현을 각각 한 번 예열한 다음, 구현마다 일곱 번씩 측정합니다. 짝수 회차와 홀수 회차에서 실행 순서를 바꿔 한 구현만 늘 같은 순서의 영향을 받는 일을 줄입니다. 정렬한 표본의 가운데 값이 중앙값입니다. 관찰한 나노초는 부하, CPU와 입력 분포, 타이머 해상도에 따라 달라집니다.

실행마다 입력과 결과를 검사합니다. 자동 검사에서는 알려진 합계, 표본 수, 정수 나노초 형식을 확인합니다. 출력의 시간이나 두 구현의 시간 순서는 고정하지 않습니다. 실제로 어떤 입력에 적용할지 판단할 때는 그 입력 크기와 짝수의 비율에서도 실험을 반복합니다.

```rust
--8<-- "examples/rust-advanced/optimization/demo.rs:rounds"
```

!!! warning "흔한 오해"
    중앙값은 큰 지연 한 번의 영향은 줄일 수 있지만 시스템 부하나 캐시의 영향을 없애지 않습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

같은 릴리스 실행 파일을 두 번 실행하고 첫 줄과 시간 두 줄을 각각 비교합니다.

```bash
mkdir -p target
opt=examples/rust-advanced/optimization
rustc --edition 2024 -D warnings -C opt-level=3 "$opt/demo.rs" -o target/opt_demo
./target/opt_demo --timings
./target/opt_demo --timings
```

시간 옵션을 빼면 아래의 고정 요약 한 줄만 출력합니다. 시간 옵션을 주면 `staged_median_ns`와 `fused_median_ns` 뒤에 각각 실측 정수가 출력됩니다.

```text
--8<-- "examples/rust-advanced/optimization/demo.expected"
```

데이터는 0부터 99까지의 패턴을 천 번 반복합니다. 한 패턴의 짝수 합 2450을 이용해 알려진 전체 합을 만들었습니다. `sample`은 예열과 모든 표본에서 이 값을 단언하므로 측정된 경로가 틀린 결과를 내면 실패합니다.

## 직접 해 보기

정렬된 입력에서 기준 이하인 값에 대해서만 두 합계 함수를 적용합니다. 시작 파일에 `#[path = "support/sum.rs"] mod sum;`을 추가합니다.

```bash
mkdir -p target/opt-practice
cp examples/rust-advanced/optimization/practice_starter.rs target/opt-practice/main.rs
cp -R examples/rust-advanced/optimization/support target/opt-practice/
```

```rust
--8<-- "examples/rust-advanced/optimization/practice_starter.rs"
```

### 1단계 · 정렬된 범위 선택하기

슬라이스에서 기준값 이하인 접두부를 찾은 뒤 전달받은 집계 함수로 합계를 구합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/optimization/practice_solution.rs:threshold"
    ```

    partition_point는 조건을 만족하는 원소가 앞에 모여 있어야 올바른 경계를 찾습니다. 오름차순 입력에서 기준과 같은 원소도 모두 포함합니다.

### 2단계 · 경계에서 동일 결과 확인하기

중복된 짝수와 홀수를 섞고 기준을 각 경계에서 바꿔 봅니다. 빈 입력과 짝수가 하나도 선택되지 않는 경계도 비교합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/optimization/practice_solution.rs:verify"
    ```

    기대 합을 직접 제시하면 구현 두 개가 똑같이 잘못된 답을 내는 경우도 찾을 수 있습니다.

### 3단계 · 시간 표본과 기대 출력 분리하기

합 8을 확인하면서 일곱 번 측정하고, 시간 옵션을 준 경우에만 중앙값을 출력합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/optimization/practice_solution.rs:timing"
    ```

    이 작은 입력은 측정 절차 연습용입니다. 이 분량의 중앙값 차이만 보고 일반적인 개선 폭을 추정할 수는 없습니다.

```bash
rustc --edition 2024 -D warnings -C opt-level=3 target/opt-practice/main.rs -o target/opt-practice/run
./target/opt-practice/run
./target/opt-practice/run --timings
```

```text
--8<-- "examples/rust-advanced/optimization/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 두 구현이 같은 값을 내는지 언제 확인하나요?"
    ??? success "정답과 해설"
        최적화 효과를 판단하기 전에 알려진 답과 대조합니다. 예제는 모든 측정에서도 합이 일치해야 통과합니다.

??? question "Q2. 왜 합계를 내기 전에 u64로 변환하나요?"
    ??? success "정답과 해설"
        u32에서 먼저 더하면 두 큰 짝수의 합이 u32를 벗어날 수 있습니다. 변환 순서도 동작을 구성하는 계약입니다.

??? question "Q3. black_box를 쓰면 결과가 바뀌나요?"
    ??? success "정답과 해설"
        입력값을 그대로 돌려주는 함수입니다. 컴파일러에 계산이 관찰될 수 있다고 가정하라는 힌트를 줍니다.

??? question "Q4. Instant로 어느 부분의 시간을 읽나요?"
    ??? success "정답과 해설"
        합계를 구하는 호출 전후의 경과 시간을 읽습니다. 입력 생성, 결과 단언, 출력은 그 구간 바깥에 둡니다.

??? question "Q5. 일곱 값 중 중앙값은 어떻게 구하나요?"
    ??? success "정답과 해설"
        정렬하고 인덱스 3의 값을 고릅니다. 자동 검사는 합계와 시간의 형식만 검사하므로 중앙값이 실행마다 달라져도 됩니다.

`quiz_check.rs`는 빈 입력, 큰 수의 합, 측정 중 계산 결과, 중앙값 선택을 확인합니다. 통합 러너는 시간 옵션을 켠 예제도 최적화 빌드로 실행합니다.

## 한 장 요약

- 중간 할당을 줄인 방식을 기존 방식과 같은 결과로 대조합니다.
- 같은 릴리스 빌드에서 실행을 반복하고 시간은 관찰값으로 기록합니다.
- [15강 병렬 파일 분석기](parallel-file-analyzer.md)에서는 스레드를 추가한 구현을 순차 기준과 대조합니다.

## 더 읽기

- [rustc Book · opt-level](https://doc.rust-lang.org/rustc/codegen-options/index.html#opt-level)
- [Cargo Book · 프로필](https://doc.rust-lang.org/cargo/reference/profiles.html)
- [표준 라이브러리 · black_box](https://doc.rust-lang.org/std/hint/fn.black_box.html)
- [표준 라이브러리 · Instant](https://doc.rust-lang.org/std/time/struct.Instant.html)
- [표준 라이브러리 · partition_point](https://doc.rust-lang.org/std/primitive.slice.html#method.partition_point)
