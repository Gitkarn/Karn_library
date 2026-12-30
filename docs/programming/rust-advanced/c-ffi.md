# 13. C FFI와 안전한 래퍼

예상 소요 65분 · 선행 지식 [심화 01강 메모리 배치·정렬](memory-layout-and-alignment.md), [심화 12강 unsafe 안전 계약](unsafe-contracts.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    C의 함수 호출 규약과 자료 배치를 맞춘 뒤, 안전한 Rust 래퍼가 포인터와 길이의 계약을 지킵니다.

## 이번 강의의 목표

- C17 소스로 오브젝트 파일을 만들고 Rust 실행 파일에 링크한다.
- 호출 규약, 필드 배치, 포인터의 접근 권한을 각각 확인한다.
- 빈 입력과 오류 상태를 Rust의 `Result`와 안전한 타입으로 처리한다.

## 먼저 예측해 보기

`[0, 5, 255]`를 C로 넘겨 합계와 0이 아닌 원소 수를 구합니다. C에는 슬라이스의 어떤 정보가 전달돼야 할까요? 빈 입력과 널 포인터의 조합은 어느 쪽에서 처리할까요?

## 이론 1. 호출 규약과 자료 배치

에디션 2024의 `unsafe extern "C"` 블록은 Rust 컴파일러가 검증할 수 없는 외부 선언을 담습니다. `extern "C"`는 Linux 대상의 C 호출 ABI를 선택합니다. 함수를 선언한 뒤 C 헤더와 심볼 이름, 매개변수의 순서와 타입, 반환 타입을 같은 대상으로 대조합니다. 이 예제의 Linux 대상에서는 C의 `size_t`와 Rust의 `usize`가 대응하고, C의 `int`는 Rust의 `c_int`에 대응합니다.

결과는 구조체를 가리키는 포인터로 반환합니다. `#[repr(C)]`가 C 구조체의 필드 순서, 정렬 및 패딩 규칙을 적용하며 `uint64_t`와 `uint32_t`에 각각 `u64`, `u32`를 맞춥니다. 다른 대상을 빌드할 때는 C 컴파일러의 대상과 Rust 대상이 같고 이 매핑을 충족하는지 확인합니다.

```rust
--8<-- "examples/rust-advanced/c-ffi/support/ffi.rs:abi"
```

!!! warning "흔한 오해"
    링커는 심볼을 연결합니다. 같은 이름을 사용했다는 사실만으로 매개변수와 필드의 타입이 일치한다고 확인할 수 없습니다.

## 이론 2. 길이와 실제 접근 범위

비어 있지 않은 입력은 살아 있는 바이트 슬라이스에서 포인터를 얻습니다. Rust가 호출이 끝날 때까지 데이터를 소유하고 C는 그 범위를 읽기만 합니다. 결과용 구조체는 Rust가 별도로 초기화하고 C가 성공 경로에서 한 번 씁니다. C 함수는 어느 포인터도 저장하거나 해제하지 않습니다. 소유권을 넘기는 API를 설계한다면 누가 언제 어느 할당자의 함수로 해제하는지 별도 계약이 필요합니다.

len이 0이면 래퍼는 널을 넘깁니다. C는 양수 길이의 널과 널 출력 포인터를 읽거나 쓰기 전에 거부합니다. 길이를 `u32::MAX`로 제한하면 0이 아닌 원소 수는 u32, 최댓값이 255인 바이트의 합은 u64에 들어갑니다.

```c
--8<-- "examples/rust-advanced/c-ffi/support/byte_stats.h"
```

!!! warning "흔한 오해"
    널 검사만으로 포인터의 배치와 수명, 길이만큼의 저장 공간을 확인할 수 없습니다. 이 근거는 안전한 슬라이스와 독립된 출력 변수를 가진 Rust 래퍼가 제공합니다.

## 이론 3. 상태 코드를 해석하는 경계

Rust의 공개 함수 `measure`는 슬라이스만 받습니다. 길이 변환에 실패하면 호출 전에 `TooLong`을 반환합니다. 정해진 범위에 들어오면 한 줄의 unsafe 호출을 수행하고, 성공 상태 0에서만 결과를 사용합니다. 다른 상태는 값으로 보존해 `ForeignStatus`로 돌려줍니다.

C 구현은 예외나 비지역 점프로 Rust 스택을 빠져나가지 않는다고 가정합니다. 언와인딩을 허용하는 ABI에는 별도 규칙이 있으므로, 이 예제의 호출에서는 정상 반환과 상태 코드만 사용합니다.

```rust
--8<-- "examples/rust-advanced/c-ffi/support/ffi.rs:wrapper"
```

!!! warning "흔한 오해"
    테스트 입력이 통과해도 전체 포인터 계약은 타입, 호출 전 검사, 양쪽 구현을 함께 읽어 검토해야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

Ubuntu 또는 WSL의 GCC 호환 `cc`를 사용합니다. 먼저 C17 오브젝트 파일을 만들고 Rust를 컴파일할 때 링커에 전달합니다.

```bash
mkdir -p target
ffi=examples/rust-advanced/c-ffi
cc -std=c17 -Wall -Wextra -Werror -pedantic -c "$ffi/support/byte_stats.c" -o target/byte_stats.o
rustc --edition 2024 -D warnings -C link-arg=target/byte_stats.o "$ffi/demo.rs" -o target/ffi_demo
./target/ffi_demo
```

```c
--8<-- "examples/rust-advanced/c-ffi/support/byte_stats.c"
```

```rust
--8<-- "examples/rust-advanced/c-ffi/demo.rs"
```

```text
--8<-- "examples/rust-advanced/c-ffi/demo.expected"
```

C에서 빌드한 `byte_stats.o`가 `measure_bytes`를 정의합니다. 링크 옵션을 빼고 다시 빌드하면 해당 심볼을 찾지 못합니다. 정상 실행에서는 결과와 원래 벡터를 확인하고, 테스트 빌드는 널과 양수 길이를 함께 받았을 때 C가 출력 변수를 바꾸지 않는지도 검사합니다.

## 직접 해 보기

`target/ffi-practice`에 시작 파일과 모듈을 복사합니다. C 오브젝트는 위에서 만든 파일을 사용합니다. 0을 결측으로 취급해 나머지 바이트의 평균을 반환하는 함수를 작성합니다.

```bash
mkdir -p target/ffi-practice
cp examples/rust-advanced/c-ffi/practice_starter.rs target/ffi-practice/main.rs
cp -R examples/rust-advanced/c-ffi/support target/ffi-practice/
```

```rust
--8<-- "examples/rust-advanced/c-ffi/practice_starter.rs"
```

### 1단계 · 안전한 모듈 연결하기

복사한 main.rs에서 ffi 모듈을 가져옵니다. 링크에 필요한 오브젝트가 Rust 소스와 따로 생성되는지 확인합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/c-ffi/practice_solution.rs:import"
    ```

    C 오브젝트는 링크 단계에서 사용하며, Rust에서는 같은 모듈의 안전한 함수를 호출합니다.

### 2단계 · 분모와 C 오류 처리하기

measure의 오류를 ?로 전파하고 0이 아닌 원소가 없으면 None을 돌려줍니다. 나머지 경우 합계를 원소 수로 나눕니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/c-ffi/practice_solution.rs:filter"
    ```

    합은 최대 255 × u32::MAX로 f64의 정수 정밀도 범위에 들어갑니다. 평균은 부동소수점에서 반올림될 수 있습니다.

### 3단계 · 일반 결과와 빈 결과 확인하기

0이 섞인 배열, 0뿐인 배열, 빈 슬라이스를 실행해 각각의 결과를 단언합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/c-ffi/practice_solution.rs:verify"
    ```

    빈 슬라이스와 0뿐인 슬라이스는 길이가 다르지만, 두 경우 모두 평균을 정의할 원소가 없습니다.

```bash
rustc --edition 2024 -D warnings -C link-arg=target/byte_stats.o target/ffi-practice/main.rs -o target/ffi-practice/run
./target/ffi-practice/run
```

```text
--8<-- "examples/rust-advanced/c-ffi/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. C 심볼을 호출하려면 Rust 선언 외에 무엇이 필요한가요?"
    ??? success "정답과 해설"
        C17로 만든 오브젝트를 실행 파일에 링크합니다. 선언의 C ABI와 결과 구조체 배치도 헤더의 타입과 맞춥니다.

??? question "Q2. C가 바이트 배열을 해제해도 되나요?"
    ??? success "정답과 해설"
        해제 권한은 Rust 벡터에 있습니다. 포인터는 호출 동안 읽기 위한 빌림이며 함수에서 저장하거나 해제할 권한을 주지 않습니다.

??? question "Q3. 빈 바이트 슬라이스는 어떻게 전달하나요?"
    ??? success "정답과 해설"
        예제는 길이 0과 널을 함께 보냅니다. C 루프가 한 번도 돌지 않으므로 널 역참조 없이 초기 결과를 돌려줍니다.

??? question "Q4. 왜 길이의 상한을 먼저 확인하나요?"
    ??? success "정답과 해설"
        최대 u32::MAX개를 받으면 nonzero가 u32에 들어갑니다. 같은 상한은 입력의 합계가 u64에 들어간다는 근거가 됩니다.

??? question "Q5. C가 실패 상태를 반환하면 결과 구조체를 사용하나요?"
    ??? success "정답과 해설"
        래퍼는 상태 코드가 0일 때만 집계를 돌려줍니다. 실패 코드는 ForeignStatus에 담아 호출자가 분기할 수 있게 합니다.

자동 확인 코드는 `quiz_check.rs`에 있습니다. 일반 실행과 C 오브젝트에 ASan·UBSan을 적용한 실행에서 같은 ABI와 경계 사례를 확인합니다.

## 한 장 요약

- 호출 ABI, 구조체 배치, 포인터의 접근 범위에는 각각 근거가 필요합니다.
- 빌림과 결과의 소유권을 Rust에 두고 C의 상태 코드는 Rust의 오류로 전달합니다.
- [14강 결과를 유지하는 최적화와 측정](optimization.md)에서 변경 전후의 동작과 비용을 비교합니다.

## 더 읽기

- [Rust Reference · 외부 블록과 ABI](https://doc.rust-lang.org/reference/items/external-blocks.html)
- [Rust Reference · C 자료 배치](https://doc.rust-lang.org/reference/type-layout.html#the-c-representation)
- [rustc Book · link-arg](https://doc.rust-lang.org/rustc/codegen-options/index.html#link-arg)
- [GCC · C 표준 옵션](https://gcc.gnu.org/onlinedocs/gcc/C-Dialect-Options.html)
- [GCC · 컴파일과 링크 단계](https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html)
