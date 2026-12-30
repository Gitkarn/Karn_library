---
title: 중급 준비 실습
---

# Rust 중급 준비 실습

예상 소요 15분 · 준비물 Rust 1.85 이상(에디션 2024)과 Cargo

주문 수량을 문자열로 받아 `u32`로 변환하는 작은 라이브러리를 검사합니다. [입문 03강의 소유권](../rust/ownership-and-move.md), [04강의 빌림](../rust/references-and-borrowing.md), [08강의 `Result`](../rust/error-handling-with-result.md), [09강의 모듈과 테스트](../rust/modules-packages-and-tests.md)를 복습합니다.

## 성공과 오류 입력 검사하기

저장소 루트에서 실습 폴더를 `target/` 아래에 복사하고 테스트합니다. 이후 편집은 복사본에 합니다.

```bash
mkdir -p target
work=$(mktemp -d target/rust-prepare.XXXXXX)
cp -R examples/rust-intermediate/prepare/{Cargo.toml,Cargo.lock,src} "$work/"
cargo test --locked --manifest-path "$work/Cargo.toml"
```

단위 테스트 요약에 `2 passed; 0 failed`가 나옵니다. `src/lib.rs`의 `pub mod quantity;`가 변환 함수와 테스트를 담은 `src/quantity.rs`를 읽어 공개 모듈로 엽니다.

```rust
--8<-- "examples/rust-intermediate/prepare/src/quantity.rs"
```

- `parse_quantity(&input)`의 `&String`은 함수가 받는 `&str`로 변환됩니다. 함수는 입력을 빌리므로 호출 뒤에도 `input`을 그대로 읽을 수 있습니다.
- `trim()`은 공백을 제외한 문자열 슬라이스를 돌려주고, `parse::<u32>()`는 변환 성공을 `Ok(42)`, 변환 오류를 `Err(...)`로 돌려줍니다.
- `rejects_non_numeric_input`은 `Err`가 오면 통과합니다. 테스트가 실패하는 경우는 단언이 기대한 결과와 다를 때입니다.

## 실패한 테스트 읽기

복사본의 `src/quantity.rs`에서 첫 번째 단언문의 `Ok(42)`를 `Ok(41)`로 바꾸고 같은 `cargo test` 명령을 실행합니다. `parses_quantity_with_spaces`가 `FAILED`가 되고, 오류 입력 테스트는 `ok`입니다. 실패 상세의 `left: Ok(42)`는 실제값, `right: Ok(41)`은 단언문의 기대값입니다. 요약은 `1 passed; 1 failed`이고 Cargo는 종료 코드 `101`을 반환합니다. 기대값을 `Ok(42)`로 되돌린 뒤 두 테스트가 모두 통과하는지 확인합니다.

## 직접 테스트 추가하기

`tests` 모듈에 `rejects_blank_input` 테스트를 추가합니다. 입력이 공백뿐일 때 오류를 돌려주면 통과하도록 작성하고 `cargo test`에서 `3 passed; 0 failed`를 확인합니다.

??? success "예시 답안"
    ```rust
    #[test]
    fn rejects_blank_input() {
        assert!(parse_quantity("   ").is_err());
    }
    ```

    `trim()` 뒤에 빈 문자열이 남습니다. `u32`로 읽을 숫자가 없으므로 `parse`는 `Err`를 돌려줍니다.

실습을 마쳤으면 [01강 소유권·이동 심화](ownership-and-partial-moves.md)에서 주문 라벨과 수량을 구조체로 묶어 봅니다. 이 수량 파서는 [11강 사용자 정의 오류](custom-errors.md)에서 주문 범위를 검사하도록 확장합니다. 전체 순서는 [중급 학습 경로](index.md#학습-경로)에서 확인합니다.
