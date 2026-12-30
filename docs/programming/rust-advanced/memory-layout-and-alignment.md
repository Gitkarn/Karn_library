# 01. 메모리 배치·정렬

예상 소요 55분 · 선행 지식 [입문 05강 구조체](../rust/structs-and-methods.md), [중급 12강 Box](../rust-intermediate/box.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    타입의 크기·정렬·필드 오프셋을 현재 대상으로 측정하고, 코드가 의존해도 되는 배치 규칙을 따로 확인합니다.

## 이번 강의의 목표

- 크기, 정렬, 필드 오프셋과 패딩의 관계를 설명한다.
- 기본 배치에서 보장하는 조건을 검사하고 `repr(C)` 구조체의 오프셋을 계산한다.
- 배열에서 원소 간격을 확인하고 지원하지 않는 정렬 지정의 컴파일 오류를 고친다.

## 먼저 예측해 보기

`u8`, `u32`, `u8`을 순서대로 선언했습니다. `u32`의 크기가 4바이트라는 사실만 가지고 두 번째 필드의 오프셋이나 구조체 전체 크기를 정할 수 있을까요? 기본 배치와 `repr(C)`에서 각각 어떤 정보가 더 필요할까요?

## 이론 1. 크기·정렬·오프셋 관찰하기

크기는 `size_of::<T>()`, 정렬은 `align_of::<T>()`로 읽습니다. 정렬이 `a`인 값은 시작 주소가 `a`의 배수여야 합니다. 정렬은 1 이상의 2의 거듭제곱입니다. 크기는 끝 패딩을 포함하며, 연속한 배열 원소의 시작점 사이 간격입니다. 크기 0인 타입도 정렬을 가질 수 있습니다.

`offset_of!(T, field)`는 구조체 시작부터 필드 시작까지의 바이트 거리를 반환합니다. 프로그램은 필드를 직접 읽거나 오프셋을 계산할 수 있으므로 패딩 바이트를 읽을 필요가 없습니다. 필드 사이에 추가한 빈 공간은 내부 패딩이고, 마지막 필드 뒤에 붙여 전체 크기를 구조체 정렬에 맞추는 공간은 끝 패딩입니다.

!!! warning "흔한 오해"
    `size_of::<T>()`에는 `T`가 가리키는 별도 할당의 크기가 포함되지 않습니다. 예를 들어 `Box<T>`의 크기는 그 핸들의 크기이며, 내부 `T`의 크기는 따로 봅니다.

## 이론 2. 기본 배치에서 검사할 조건

```rust
--8<-- "examples/rust-advanced/memory-layout-and-alignment/demo.rs:types"
```

표현을 지정하지 않은 `Native`의 기본 표현은 `Rust`입니다. 각 필드가 자기 정렬에 맞고 필드들이 겹치지 않으며, 구조체 정렬은 필드 중 가장 큰 정렬 이상입니다. 크기가 0인 필드는 다른 필드와 시작 주소가 같을 수 있습니다. 예제는 크기가 있는 필드의 오프셋과 점유 범위를 검사합니다.

!!! warning "흔한 오해"
    기본 배치는 선언 순서대로 값을 놓는다는 보장이 없습니다. `offset_of!`의 결과는 관찰값이며, 다른 빌드에서도 수치가 유지된다고 가정하면 배치에 의존하는 코드가 깨질 수 있습니다.

## 이론 3. repr(C)의 구조체 배치 계산하기

```rust
--8<-- "examples/rust-advanced/memory-layout-and-alignment/demo.rs:c_layout"
```

`Header`는 선언 순서대로 필드를 배치합니다. 현재 위치를 다음 필드 정렬의 배수로 올림한 뒤 그 필드의 크기를 더합니다. 첫 `u8` 다음에는 현재 대상의 `u32` 정렬에 맞춰 `count`가 시작합니다. `ready`는 `count` 뒤의 바이트에서 시작합니다. 이 구조체에는 별도 정렬 변경 속성이 없으므로 가장 큰 필드 정렬이 구조체 정렬이고, 마지막 필드 끝을 그 정렬에 맞춰 올림하면 전체 크기입니다. 예제의 `round_up`은 이 작은 타입의 계산을 표현하며, 임의 입력으로 할당 크기를 계산할 때는 오버플로 처리까지 필요합니다.

!!! warning "흔한 오해"
    `repr(C)`는 대상의 필드 정렬과 크기를 사용합니다. 또한 바깥 구조체에 붙인 속성이 내부 필드 타입의 기본 배치를 바꾸지 않습니다. 패딩이나 바이트 순서에 의존하는 파일 형식은 `to_le_bytes`나 `to_be_bytes` 등으로 정해진 바이트를 직접 구성하세요.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-advanced/memory-layout-and-alignment/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-advanced/memory-layout-and-alignment/demo.rs"
```

```text
--8<-- "examples/rust-advanced/memory-layout-and-alignment/demo.expected"
```

현재 대상에서 측정한 수치를 보려면 복사본의 `main`에 `dbg!(size_of::<Header>(), align_of::<Header>(), offset_of!(Header, count));`를 추가합니다. 기본 표현도 같은 도구로 관찰할 수 있지만 두 표현에서 크기가 같을 수도 있습니다.

### 잘못된 정렬 요청 확인하기

`repr(align(3))`은 정렬을 3으로 올리려 하지만 3은 2의 거듭제곱이 아니므로 컴파일이 실패합니다. 오류 코드를 확인합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/memory-layout-and-alignment/invalid_alignment.rs --out-dir target
```

```rust
--8<-- "examples/rust-advanced/memory-layout-and-alignment/invalid_alignment.rs"
```

```text
--8<-- "examples/rust-advanced/memory-layout-and-alignment/invalid_alignment.compile_fail"
```

### 유효한 정렬로 바꾸기

속성의 인수를 4로 바꾸고, 정렬이 최소 4인지와 전체 크기가 정렬의 배수인지를 검사합니다. 예제에서는 구조체의 절대 크기를 기대 출력에 고정하지 않습니다.

```bash
rustc --edition 2024 -D warnings examples/rust-advanced/memory-layout-and-alignment/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-advanced/memory-layout-and-alignment/recovered.rs"
```

```text
--8<-- "examples/rust-advanced/memory-layout-and-alignment/recovered.expected"
```

## 직접 해 보기

`examples/rust-advanced/memory-layout-and-alignment/practice_starter.rs`를 `target/practice.rs`로 복사합니다. 기본 필드 읽기 검사는 유지하고 아래 코드를 해당 순서로 `main`에 추가합니다. `std::mem`의 `align_of`, `offset_of`, `size_of`를 가져오세요.

```rust
--8<-- "examples/rust-advanced/memory-layout-and-alignment/practice_starter.rs"
```

### 1단계 · 필드 오프셋 구하기

`Entry`의 세 필드가 어디에 놓이는지 측정하기 전에 대상의 크기와 정렬로 계산합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/memory-layout-and-alignment/practice_solution.rs:offsets"
    ```

    두 번째 필드의 타입은 정렬 1인 `u8`입니다. 세 번째 필드 직전 위치는 `u32` 정렬에 맞춰 올립니다.

### 2단계 · 끝 패딩까지 검사하기

가장 큰 필드 정렬을 구하고 마지막 필드의 끝을 구조체 정렬에 맞춰 올림합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/memory-layout-and-alignment/practice_solution.rs:tail"
    ```

    마지막 필드 끝이 이미 정렬에 맞으면 끝 패딩의 길이는 0입니다.

### 3단계 · 배열 원소 간격 비교하기

원소 두 개의 주소 차이가 `size_of::<Entry>()`와 같은지 확인합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/memory-layout-and-alignment/practice_solution.rs:stride"
    ```

    `addr()`로 주소 숫자만 비교합니다. 포인터 역참조나 객체의 패딩 읽기 없이 간격을 확인할 수 있습니다.

```bash
rustc --edition 2024 -D warnings target/practice.rs --out-dir target
./target/practice
```

```text
--8<-- "examples/rust-advanced/memory-layout-and-alignment/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 구조체 크기가 마지막 필드의 끝보다 클 수 있나요?"
    ??? success "정답과 해설"
        그럴 수 있습니다. 배열의 다음 원소도 올바르게 정렬되도록 전체 크기에 끝 패딩이 들어갈 수 있습니다.

??? question "Q2. 기본 배치에서 선언이 먼저인 필드가 낮은 오프셋을 갖나요?"
    ??? success "정답과 해설"
        선언 순서는 보장되지 않습니다. 필드의 정렬과 겹치지 않는다는 조건을 사용하고 실제 오프셋은 해당 빌드에서 측정합니다.

??? question "Q3. repr(C)에서 다음 필드 오프셋은 어떻게 정하나요?"
    ??? success "정답과 해설"
        직전 필드의 끝 이상인 위치 중에서 다음 필드 정렬의 배수인 가장 작은 값을 사용합니다.

??? question "Q4. usize 두 개를 담은 배열의 크기는 항상 16바이트인가요?"
    ??? success "정답과 해설"
        대상별로 `usize` 크기가 달라집니다. 배열 크기는 해당 대상에서 `2 * size_of::<usize>()`입니다.

??? question "Q5. repr(C) 구조체를 그대로 네트워크 형식으로 쓰면 되나요?"
    ??? success "정답과 해설"
        전송 형식의 필드 너비와 바이트 순서를 정하고 필드별로 인코딩합니다. 구조체에는 패딩이 있을 수 있고 이 속성은 바이트 순서를 정하지 않습니다.

## 한 장 요약

- 기본 표현의 보장과 현재 빌드에서 관찰한 값을 구분합니다.
- `repr(C)`가 붙은 일반 구조체는 대상의 정렬을 사용해 선언 순서대로 배치하고 전체 크기를 올림합니다.
- 배치 검증은 오프셋과 크기 같은 속성을 비교합니다. [02강 Drop과 자원 관리](drop-and-resource-management.md)에서 배치와 별개로 값이 정리되는 순서를 봅니다.

## 더 읽기

- [Rust Reference · 타입 배치](https://doc.rust-lang.org/reference/type-layout.html)
- [표준 라이브러리 · offset_of!](https://doc.rust-lang.org/std/mem/macro.offset_of.html)
- [표준 라이브러리 · size_of](https://doc.rust-lang.org/std/mem/fn.size_of.html)
- [표준 라이브러리 · align_of](https://doc.rust-lang.org/std/mem/fn.align_of.html)
