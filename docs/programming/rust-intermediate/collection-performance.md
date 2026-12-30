# 09. 컬렉션 성능

예상 소요 55분 · 선행 지식 [입문 07강 컬렉션과 문자열](../rust/collections-and-strings.md), [08강 Iterator](iterators.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    두 컬렉션의 키 조회 비용을 비교하고, 결과 검증과 시간 측정을 따로 실행합니다.

## 이번 강의의 목표

- `Vec<(u32, usize)>`와 `HashMap<u32, usize>`로 같은 작업 ID의 등장 횟수를 구한다.
- 위치 조회, 키 조회, 삽입과 용량 증가의 비용을 구분한다.
- 전체 레코드 수와 고유 키 수를 따로 바꾸고 최적화 빌드에서 집계 시간을 반복 측정한다.

## 먼저 예측해 보기

`[42, 7, 42, 9, 7, 42]`를 집계하면 몇 쌍을 저장하나요? 42번 작업의 횟수가 벡터의 42번 위치에 있을까요?

## 이론 1. 위치 조회와 키 조회

벡터에서 `iter_mut().find(...)`로 키를 찾습니다. 있으면 횟수를 늘리고 없으면 끝에 쌍을 추가합니다.

```rust
--8<-- "examples/rust-intermediate/collection-performance/demo.rs:vec_count"
```

벡터의 위치 조회는 O(1)입니다. 키를 검색하면 최악에 저장된 쌍을 모두 비교합니다. `push`는 **분할 상환** O(1)입니다. 여러 번 추가할 때 간헐적인 증가 비용을 전체 호출에 나눠 계산합니다. 중간에 삽입하면 뒤 원소를 미는 비용도 듭니다.

`HashMap`은 키를 해싱합니다. `entry(key).or_insert(0)`은 기존 값 또는 새 값 0의 가변 참조를 반환합니다.

```rust
--8<-- "examples/rust-intermediate/collection-performance/demo.rs:map_count"
```

고정 크기 정수 키에서 맵의 조회는 기대 O(1), 삽입은 기대 분할 상환 O(1)입니다. 충돌과 용량 증가는 개별 호출의 비용에 영향을 줍니다.

!!! warning "흔한 오해"
    `rows[42]`의 42는 위치입니다. 이 예제는 키를 처음 발견한 순서대로 쌍을 저장합니다.

## 이론 2. 길이와 용량

`len()`은 저장한 원소 수입니다. `Vec::capacity()`는 버퍼가 담을 수 있는 원소 수, `HashMap::capacity()`는 재할당 없이 담을 수 있는 원소 수의 하한입니다.

용량이 부족하면 벡터는 버퍼를 늘리면서 원소를 옮길 수 있고, 맵은 테이블을 늘리면서 항목을 재배치할 수 있습니다. `with_capacity(k)`는 적어도 `k`개를 담을 여유를 확보합니다. 크게 예약하면 증가 비용이 줄 수 있지만 쓰지 않는 메모리가 늘어납니다.

!!! warning "흔한 오해"
    `with_capacity(16)` 직후 길이는 0입니다. 실제 용량과 증가 배율은 고정값으로 가정하지 않습니다.

## 이론 3. 입력 건수와 고유 키 수

`n`은 입력 건수, `k`는 최종 고유 키 수입니다. 위 입력은 `n=6`, `k=3`입니다. 집계만 보면 벡터는 건당 최대 `k`개를 비교해 최악 O(nk), 맵은 고정 크기 키에서 기대 O(n)입니다.

두 집계 결과를 키로 정렬하면 각 키와 횟수가 일치하는지 확인할 수 있습니다.

```rust
--8<-- "examples/rust-intermediate/collection-performance/demo.rs:compare"
```

!!! warning "흔한 오해"
    `HashMap`의 순회 순서는 계약으로 보장되지 않습니다. CI는 두 결과를 정렬해 비교하며, 속도 순위나 용량의 증가 배율을 검사하지 않습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/collection-performance/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/collection-performance/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/collection-performance/demo.expected"
```

### 키를 위치로 사용해 실패하고 복구하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/collection-performance/key_as_index.rs --out-dir target
./target/key_as_index
```

```rust
--8<-- "examples/rust-intermediate/collection-performance/key_as_index.rs"
```

컴파일은 성공하고 실행 중에 패닉이 발생합니다.

```text
--8<-- "examples/rust-intermediate/collection-performance/key_as_index.panic"
```

벡터에서 `find`로, 맵에서 `get`으로 키를 찾습니다. 누락된 키는 `None`으로 처리합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/collection-performance/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/collection-performance/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/collection-performance/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/collection-performance/practice_starter.rs`를 `target/practice.rs`로 복사합니다.

```rust
--8<-- "examples/rust-intermediate/collection-performance/practice_starter.rs"
```

### 1단계 · 전체 건수와 고유 키 수 따로 바꾸기

`0..k`의 키를 반복해서 `n`건을 만듭니다. `(4_000, 16)`, `(16_000, 16)`, `(16_000, 512)`를 차례로 비교합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/collection-performance/practice_solution.rs:input"
    ```

    `1 <= k <= n`이므로 모든 키가 적어도 한 번 등장합니다. 첫 비교에서는 `n`이, 두 번째 비교에서는 `k`가 커집니다.

### 2단계 · 집계 결과와 용량 비교하기

각 입력을 용량 요청 0과 `k`로 각각 집계합니다. 정렬 결과, 최종 쌍 개수, 횟수의 합을 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/collection-performance/practice_solution.rs:aggregate"
    ```

    길이는 `k`, 횟수의 합은 `n`, 최종 용량은 `k` 이상입니다. 용량은 원소 수 단위입니다.

### 3단계 · 최적화 빌드로 집계 시간 반복 측정하기

`--measure`를 주면 같은 입력과 용량으로 각각 한 번 예열하고, 순서를 바꿔 가며 9번씩 재서 중앙값을 구합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/collection-performance/practice_solution.rs:measure"
    ```

    `Instant`로 컬렉션 생성과 집계를 잽니다. 입력 생성, 정렬, 검증, 출력, 결과 해제는 측정 밖입니다. `black_box`는 최적화를 제한하는 힌트입니다.

```bash
rustc --edition 2024 -D warnings -O examples/rust-intermediate/collection-performance/practice_solution.rs --out-dir target
./target/practice_solution
./target/practice_solution --measure
./target/practice_solution --measure
```

편집본은 소스를 `target/practice.rs`로 바꾸어 빌드하고 `./target/practice`로 실행합니다. 옵션 없이 실행하면 다음 줄이 출력됩니다.

```text
--8<-- "examples/rust-intermediate/collection-performance/practice_solution.expected"
```

측정 모드는 최종 용량과 시간 중앙값을 출력합니다. `k` 고정, `n` 고정, 같은 입력에서 용량만 예약한 경우를 비교합니다. 키 분포, 해시 시드, 시스템 부하에 따라 시간과 순위가 달라질 수 있습니다.

## 확인 퀴즈

??? question "Q1. 입력이 10,000건이고 서로 다른 키가 20개면 n과 k는 각각 얼마인가요?"
    ??? success "정답과 해설"
        `n=10,000`, `k=20`입니다. 입력은 10,000건을 모두 읽고 집계에는 20쌍이 남습니다.

??? question "Q2. Vec에서 위치 7을 읽는 것과 키 7을 찾는 비용은 어떻게 다른가요?"
    쌍은 키 순서로 정렬되어 있지 않습니다.

    ??? success "정답과 해설"
        유효한 위치 7은 O(1)로 읽습니다. 키 7은 앞에서부터 검색하며, 키가 끝에 있거나 없으면 현재 들어 있는 쌍을 모두 비교합니다.

??? question "Q3. Vec::with_capacity(16) 직후 len과 capacity는 얼마인가요?"
    아직 원소를 추가하지 않았습니다.

    ??? success "정답과 해설"
        길이는 0, 용량은 적어도 16입니다. 실제 용량에 도달하기 전까지 그 버퍼에 원소를 추가할 수 있습니다.

??? question "Q4. HashMap의 get과 entry는 각각 언제 쓰나요?"
    ??? success "정답과 해설"
        `get`은 기존 값을 조회해 참조 또는 `None`을 반환합니다. `entry`는 해당 키의 점유 상태를 다루며, `or_insert(0)`으로 처음 등장한 키를 초기화할 수 있습니다.

??? question "Q5. 어느 컬렉션이 빠른지 CI가 단정할 수 있나요?"
    ??? success "정답과 해설"
        이 실습의 CI는 키로 정렬한 집계 결과가 같은지 검사합니다. 시간 비교는 최적화한 실행 파일로 여러 번 측정해 해당 환경에서 해석합니다.

## 한 장 요약

- 위치를 아는 벡터 조회와 키를 찾는 선형 검색은 비용이 다릅니다. 맵에서는 `entry`로 키를 조회하고 값을 갱신할 수 있습니다.
- `n`은 처리할 레코드 수, `k`는 집계에 저장할 쌍의 수입니다. 용량을 충분히 예약하면 집계 중 증가를 줄일 수 있습니다.
- 정렬한 결과로 정확성을 확인하고, 최적화 빌드의 반복 측정으로 시간의 경향을 관찰합니다.
- [10강 문자열 UTF-8](strings-and-utf8.md)에서는 문자열의 바이트 위치를 읽고 안전한 접두사를 구합니다.

## 더 읽기

- [표준 라이브러리 · 컬렉션의 연산 비용](https://doc.rust-lang.org/std/collections/index.html#cost-of-collection-operations)
- [표준 라이브러리 · Vec의 용량과 재할당](https://doc.rust-lang.org/std/vec/struct.Vec.html#capacity-and-reallocation)
- [표준 라이브러리 · HashMap의 Entry API](https://doc.rust-lang.org/std/collections/struct.HashMap.html#entry-api)
- [표준 라이브러리 · HashMap::capacity](https://doc.rust-lang.org/std/collections/struct.HashMap.html#method.capacity)
- [표준 라이브러리 · Instant](https://doc.rust-lang.org/std/time/struct.Instant.html)
- [표준 라이브러리 · black_box](https://doc.rust-lang.org/std/hint/fn.black_box.html)
