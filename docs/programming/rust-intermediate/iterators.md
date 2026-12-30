# 08. Iterator

예상 소요 45분 · 선행 지식 [입문 07강 컬렉션과 문자열](../rust/collections-and-strings.md), [중급 05강 Trait Bound·where](trait-bounds-and-where.md), [07강 클로저](closures.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    원소를 읽을지, 수정할지, 소유할지에 따라 반복자를 고릅니다. `sum`이 원소를 요청할 때 `filter`와 `map`이 실행됩니다.

## 이번 강의의 목표

- `Vec<Job>`에서 `iter`, `iter_mut`, `into_iter`가 내놓는 원소의 타입과 순회 뒤 벡터의 상태를 설명한다.
- `filter`, `map`, `sum`으로 필터링, 변환, 집계를 연결하고 클로저의 실행 순서를 확인한다.
- 중간 벡터 없이 집계하고 반복문의 결과와 비교한다.

## 먼저 예측해 보기

[07강](closures.md)의 작업 대기열 `scan=3`, `build=5`, `test=9`분으로 다시 시작합니다. 각각 1분을 더했을 때 6분 이상인 작업은 무엇인가요? `filter`와 `map`을 잇는 즉시 로그가 찍힐까요?

## 이론 1. Vec에서 어떤 원소를 받을지 고르기

`Iterator`의 `Item`은 원소 타입입니다. `next(&mut self)`는 다음 원소를 `Some(item)`으로 반환하며, 벡터 순회를 마치면 `None`을 반환합니다.

| `Vec<Job>`에서 호출 | `Item` | 원래 벡터 |
|---|---|---|
| `jobs.iter()` | `&Job` | 공유 빌림이 끝난 뒤 다시 쓸 수 있다. |
| `jobs.iter_mut()` | `&mut Job` | 가변 빌림이 끝난 뒤 다시 쓸 수 있다. 원소에서 바꾼 값이 남는다. |
| `jobs.into_iter()` | `Job` | 벡터를 반복자에 넘기므로 원래 바인딩을 다시 쓸 수 없다. |

```rust
--8<-- "examples/rust-intermediate/iterators/demo.rs:borrows"
```

`into_iter()`로 소유한 작업에서 `label: String`을 옮길 수 있습니다.

```rust
--8<-- "examples/rust-intermediate/iterators/demo.rs:consume"
```

!!! warning "흔한 오해"
    `iter_mut()`로 빌린 동안 벡터에 `push`를 호출할 수 없습니다.

## 이론 2. 어댑터 연결과 실제 평가 시점

`filter`와 `map`은 새 반복자를 만드는 어댑터입니다. `filter`는 `FnMut(&Self::Item) -> bool`로 원소를 고르고, `map`은 `FnMut(Self::Item) -> B`로 소요 시간을 꺼냅니다. 이 예제에서 각 클로저의 인자 타입은 `&&Job`과 `&Job`입니다. 자동 역참조 덕분에 둘 다 `job.minutes`로 읽습니다.

```rust
--8<-- "examples/rust-intermediate/iterators/demo.rs:lazy"
```

`pipeline ready`가 먼저 찍힙니다. `sum()`이 `scan`에는 `filter`만, `build`와 `test`에는 `filter`와 `map`을 실행하게 합니다.

!!! warning "흔한 오해"
    조건을 통과한 원소는 바로 변환돼 합계에 반영됩니다.

## 이론 3. 반복문과 합계 비교하기

두 함수는 `&[Job]`을 빌려 읽고 `u32`를 반환합니다.

```rust
--8<-- "examples/rust-intermediate/iterators/demo.rs:totals"
```

두 구현 모두 중간 벡터 없이 조건을 통과한 6분과 10분을 더해 16을 냅니다. 빈 입력에서는 `sum::<u32>()`가 0을 반환하고, `for`의 합계도 초깃값 0에 머뭅니다.

!!! warning "흔한 오해"
    `sum()`은 자신에게 전달된 반복자 값을 소비합니다. `iter()`를 사용했다면 원래 벡터에서 새 반복자를 만들 수 있습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/iterators/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/iterators/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/iterators/demo.expected"
```

### 컴파일 실패 확인하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/iterators/mutate_through_iter.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/iterators/use_vec_after_into_iter.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/iterators/use_iterator_after_sum.rs --out-dir target
```

첫 파일은 `iter()`가 준 공유 참조를 통해 값을 바꾸려 합니다.

```rust
--8<-- "examples/rust-intermediate/iterators/mutate_through_iter.rs"
```

```text
error[E0594]: cannot assign to `*value`, which is behind a `&` reference
```

두 번째 파일에서 `labels`는 `into_iter()`에 이동한 벡터입니다.

```rust
--8<-- "examples/rust-intermediate/iterators/use_vec_after_into_iter.rs"
```

```text
error[E0382]: borrow of moved value: `labels`
```

세 번째 파일은 `sum()`이 소비한 반복자로 `count()`를 호출합니다.

```rust
--8<-- "examples/rust-intermediate/iterators/use_iterator_after_sum.rs"
```

```text
error[E0382]: use of moved value: `pipeline`
```

복구 파일은 `iter_mut()`로 값을 수정하고 `iter()`로 이름을 빌립니다. 클로저로 `sum()`과 `count()`에 새 반복자를 각각 넘깁니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/iterators/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/iterators/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/iterators/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/iterators/practice_starter.rs`를 `target/practice.rs`로 복사합니다.

```rust
--8<-- "examples/rust-intermediate/iterators/practice_starter.rs"
```

### 1단계 · 작업을 읽은 뒤 소요 시간 늘리기

첫 반복문은 `iter()`로 작업을 읽습니다. 두 번째 반복문은 `iter_mut()`로 모든 작업에 2분을 더합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/iterators/practice_solution.rs:adjust"
    ```

    `jobs`를 가변으로 선언합니다. 갱신 뒤 두 작업의 소요 시간은 4분과 9분입니다.

### 2단계 · 합계 두 가지와 빈 입력 비교하기

4분 이상인 작업을 골라 두 방식으로 합계를 구하는 `totals(&[Job]) -> (u32, u32)`를 작성합니다. `totals(&jobs)`가 `(13, 13)`, `totals(&[])`가 `(0, 0)`인지 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/iterators/practice_solution.rs:totals"
    ```

    4분인 작업까지 포함합니다. 두 방식 모두 조건을 통과한 값을 합계에 바로 더합니다.

### 3단계 · 벡터를 소비해 작업 이름 넘기기

합계를 구한 뒤 `into_iter()`로 소유한 작업을 받아 이름을 `String` 바인딩으로 옮겨 출력합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/iterators/practice_solution.rs:consume"
    ```

    `job`은 `Job` 값이므로 `String` 필드의 소유권을 `label`에 넘길 수 있습니다.

아래 명령의 소스 경로를 `target/practice.rs`로 바꿔 편집본을 빌드한 뒤 `./target/practice`로 결과를 비교합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/iterators/practice_solution.rs --out-dir target
./target/practice_solution
```

```text
--8<-- "examples/rust-intermediate/iterators/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 어떤 메서드가 &Job, &mut Job, Job을 각각 내놓나요?"
    원래 `Vec<Job>` 바인딩을 다시 쓸 수 있는지도 생각합니다.

    ??? success "정답과 해설"
        `iter()`는 `&Job`, `iter_mut()`는 `&mut Job`, `into_iter()`는 `Job`을 내놓습니다. 처음 두 방식에서는 빌림이 끝난 뒤 원래 벡터를 쓸 수 있습니다.

??? question "Q2. iter()의 원소에 filter와 map을 연결하면 각 클로저에 어떤 타입이 들어오나요?"
    `filter`는 판별한 원소를 계속 전달할 수 있어야 합니다.

    ??? success "정답과 해설"
        `filter`에는 `&Item`인 `&&Job`이, `map`에는 `Item`인 `&Job`이 들어옵니다.

??? question "Q3. filter와 map을 만든 직후 map의 로그는 몇 줄 출력되나요?"
    아직 `sum()`을 호출하지 않았습니다.

    ??? success "정답과 해설"
        0줄입니다. `sum()`이 원소를 요청하면 조건을 통과한 두 작업에서 `map`이 실행됩니다.

??? question "Q4. jobs.iter()에서 만든 반복자를 sum으로 소비한 뒤 무엇을 재사용할 수 있나요?"
    원소를 빌린 벡터와 `sum()`에 넘긴 반복자를 구분합니다.

    ??? success "정답과 해설"
        `jobs`를 읽거나 새 반복자를 만들 수 있습니다. `sum()`에 넘긴 반복자 값은 이동했습니다.

??? question "Q5. 빈 입력과 모든 원소가 필터에서 제외된 입력의 합은 무엇인가요?"
    반복문은 합계 0에서 시작합니다.

    ??? success "정답과 해설"
        둘 다 0입니다. 더할 원소가 없습니다.

## 한 장 요약

- `iter()`는 읽을 참조, `iter_mut()`는 수정할 참조, `into_iter()`는 소유한 원소를 내놓습니다.
- `filter`와 `map`을 잇는 동안에는 원소별 코드가 실행되지 않습니다. `sum`에서 원소를 하나씩 집계합니다.
- 중간 벡터를 만들지 않는 반복자와 반복문의 합계가 일반 입력과 빈 입력에서 일치합니다.
- [09강 컬렉션 성능](collection-performance.md)에서는 같은 키를 벡터와 해시 맵에 집계하고 연산 비용을 비교합니다.

## 더 읽기

- [The Rust Programming Language · 반복자와 지연 평가](https://doc.rust-lang.org/book/ch13-02-iterators.html)
- [표준 라이브러리 · 슬라이스 iter](https://doc.rust-lang.org/std/primitive.slice.html#method.iter)
- [표준 라이브러리 · 슬라이스 iter_mut](https://doc.rust-lang.org/std/primitive.slice.html#method.iter_mut)
- [표준 라이브러리 · Vec의 IntoIterator](https://doc.rust-lang.org/std/vec/struct.Vec.html#impl-IntoIterator-for-Vec%3CT,+A%3E)
- [표준 라이브러리 · Iterator::filter](https://doc.rust-lang.org/std/iter/trait.Iterator.html#method.filter)
- [표준 라이브러리 · Iterator::map](https://doc.rust-lang.org/std/iter/trait.Iterator.html#method.map)
- [표준 라이브러리 · Iterator::sum](https://doc.rust-lang.org/std/iter/trait.Iterator.html#method.sum)
