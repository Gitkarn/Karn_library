# 14. 테스트·문서화

예상 소요 50분 · 선행 지식 [입문 09강 모듈·패키지와 테스트](../rust/modules-packages-and-tests.md), [11강 사용자 정의 오류](custom-errors.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    내부 규칙은 단위 테스트, 호출자가 보는 계약은 통합 테스트, 문서에 실린 호출 예는 문서 테스트로 검증합니다.

## 이번 강의의 목표

- 성공값과 구체적인 오류 변형을 단언하는 단위 테스트를 작성한다.
- `tests/`에서 공개 API만 사용하는 통합 테스트를 실행한다.
- `///`로 호출 방법과 오류 조건을 설명하고, 문서의 예제가 `cargo test`에서 실행되는지 확인한다.

## 먼저 예측해 보기

점수가 100 이하여야 한다는 규칙을 비공개 함수 `in_range`에 넣었습니다. `src/lib.rs`의 자식 테스트 모듈과 `tests/public_api.rs` 중 어디에서 이 함수를 직접 호출할 수 있을까요? 문서에 보여 준 `parse_score(" 42 ")` 호출이 실제로 성공하는지 어떻게 확인할까요?

## 이론 1. 같은 크레이트에서 성공과 실패 검사하기

```rust
--8<-- "examples/rust-intermediate/testing-and-documentation/src/lib.rs:unit"
```

`#[cfg(test)]`는 라이브러리를 테스트 대상으로 컴파일하는 경우에만 이 모듈을 포함합니다. `#[test]`는 하네스가 실행할 함수를 표시합니다. `tests`는 라이브러리의 자식 모듈이므로 `use super::*;`로 가져온 비공개 `in_range`도 호출할 수 있습니다.

`assert_eq!(실제값, 기대값)`은 두 값을 비교합니다. 실패 분기에서 `matches!`는 `Err` 안에 기대한 열거형 변형이 들어 있는지 검사합니다. 점수 변환 오류와 범위 오류는 [11강](custom-errors.md)에서 배운 방식처럼 서로 다른 변형으로 구분합니다.

!!! warning "흔한 오해"
    `is_err()`만 단언하면 엉뚱한 종류의 오류가 반환되어도 테스트가 통과할 수 있습니다. 호출자가 구분해야 하는 오류라면 변형과 필요한 데이터까지 검사합니다.

## 이론 2. 공개 API를 호출자로서 사용하기

```rust
--8<-- "examples/rust-intermediate/testing-and-documentation/tests/public_api.rs"
```

Cargo는 `tests/` 바로 아래의 Rust 파일을 별도 통합 테스트 크레이트로 빌드합니다. 이 예제는 `lesson-scores` 패키지의 라이브러리를 기본 크레이트 이름인 `lesson_scores`로 가져옵니다. `pub`으로 공개된 `parse_score`와 `ScoreError`를 사용해 유효한 양쪽 경계와 범위 오류에 실리는 값을 검사합니다.

!!! warning "흔한 오해"
    테스트에 쓰인 파일이 같은 저장소나 패키지 안에 있어도, 별도 크레이트라는 공개 범위는 그대로 적용됩니다. `in_range`의 동작은 공개 함수의 반환값을 통해 확인할 수 있습니다.

## 이론 3. 문서 속 코드를 테스트로 실행하기

```rust
--8<-- "examples/rust-intermediate/testing-and-documentation/src/lib.rs:doctest"
```

`///`는 바로 다음 항목의 문서에 붙습니다. `# Errors`에는 어떤 조건에서 어떤 오류가 나오는지 쓰고, `# Examples`에는 호출자가 직접 사용할 수 있는 코드를 넣습니다. 라이브러리의 Rust 코드 블록은 `cargo test`에서 rustdoc의 문서 테스트로 컴파일되고, 이 예제처럼 별도 표시가 없으면 실행도 됩니다.

!!! warning "흔한 오해"
    문서를 생성하는 `cargo doc`와 문서 속 코드를 검사하는 `cargo test --doc`은 목적이 다릅니다. 예제가 성공했다는 사실은 코드에서 실제로 단언한 입력과 출력에 한해서 확인됩니다.

## 예시 따라가기

저장소 루트에서 Cargo 프로젝트를 복사합니다. 아래 명령과 실습에서 같은 셸의 `work`를 사용합니다.

```bash
mkdir -p target
work=$(mktemp -d target/rust-tests.XXXXXX)
cp -R examples/rust-intermediate/testing-and-documentation/{Cargo.toml,Cargo.lock,src,tests} "$work/"
cargo test --locked --manifest-path "$work/Cargo.toml"
```

라이브러리의 공개 API는 공백을 제거한 뒤 숫자를 읽습니다. `u16`으로 변환할 수 없는 음수, 빈 문자열, 매우 큰 수는 `InvalidNumber`로 처리합니다. 변환에는 성공했지만 100보다 큰 값은 `OutOfRange`에 해당 값을 담습니다.

```rust
--8<-- "examples/rust-intermediate/testing-and-documentation/src/lib.rs:api"
```

실행 결과에서 `src/lib.rs`의 단위 테스트 3개, `tests/public_api.rs`의 통합 테스트 2개, `Doc-tests lesson_scores`의 문서 테스트 2개가 통과하는지 확인합니다. 아래처럼 대상별로 다시 실행할 수 있습니다.

```bash
cargo test --locked --manifest-path "$work/Cargo.toml" --lib
cargo test --locked --manifest-path "$work/Cargo.toml" --test public_api
cargo test --locked --manifest-path "$work/Cargo.toml" --doc
cargo doc --locked --no-deps --manifest-path "$work/Cargo.toml"
```

마지막 명령은 복사본 아래 `target/doc/lesson_scores/index.html`에 문서를 만듭니다. `CARGO_TARGET_DIR`을 지정했다면 그 경로 아래에서 찾습니다.

### 경계에서 실패를 재현하고 고치기

복사본 `src/lib.rs`의 `in_range`에서 `score <= 100`을 `score < 100`으로 바꿉니다. 공개 계약은 양쪽 경계를 포함하므로 라이브러리의 비교식을 일부러 어긴 경우입니다.

```bash
cargo test --locked --manifest-path "$work/Cargo.toml" --lib checks_private_range_boundary
cargo test --locked --manifest-path "$work/Cargo.toml" --test public_api accepts_both_endpoints
```

첫 명령에서는 `assertion failed: in_range(100)`, 두 번째에서는 실제값 `Err(OutOfRange(100))`과 기대값 `Ok(100)`을 확인합니다. 실패한 두 명령은 개별로 실행합니다. `score <= 100`으로 되돌린 뒤 전체 `cargo test --locked --manifest-path "$work/Cargo.toml"`을 실행해 세 종류 모두 다시 통과하는지 봅니다.

## 직접 해 보기

복사본에서 입력을 처리하는 라이브러리 함수는 두고, `src/lib.rs`의 `#[cfg(test)] mod tests` 블록과 `tests/public_api.rs`를 지웁니다. `///`에서는 두 개의 예제 코드 블록을 지운 뒤 아래 순서로 테스트를 다시 붙입니다.

### 1단계 · 성공, 변환 실패, 경계 단위 테스트 추가하기

공백이 있는 정상값 42와 숫자가 아닌 입력을 테스트합니다. 자식 테스트 모듈에서 `in_range`를 직접 호출해 0, 100, 101을 검사합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/testing-and-documentation/src/lib.rs:unit"
    ```

    `--lib`로 실행합니다. 범위 밖 101과 숫자가 아닌 입력은 서로 다른 분기를 거칩니다.

### 2단계 · 공개 계약을 통합 테스트로 묶기

`tests/public_api.rs`를 만듭니다. 0과 100은 성공하고 101의 오류에는 원래 수치가 들어 있는지 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/testing-and-documentation/tests/public_api.rs"
    ```

    `--test public_api`로 실행합니다. `in_range`를 공개할 필요 없이 호출자의 반환값을 확인할 수 있습니다.

### 3단계 · 문서에 성공과 오류 예제 붙이기

`parse_score`의 `# Examples` 아래에 성공과 실패를 보여 주는 Rust 코드 블록 두 개를 씁니다. 각 블록에서 필요한 항목을 직접 가져오고 반환값을 단언합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/testing-and-documentation/src/lib.rs:doctest"
    ```

    문서 주석 전체를 위 답안으로 교체한 뒤 `--doc`로 두 예제를 검증합니다. 마지막으로 대상 옵션을 빼고 7개 테스트를 실행합니다.

## 확인 퀴즈

??? question "Q1. #[cfg(test)]와 #[test]는 같은 역할인가요?"
    ??? success "정답과 해설"
        `#[cfg(test)]`는 테스트 구성에서 컴파일할 항목을 고릅니다. `#[test]`는 하네스가 실행할 테스트 함수를 표시합니다.

??? question "Q2. tests/public_api.rs에서 비공개 in_range를 호출할 수 있나요?"
    ??? success "정답과 해설"
        별도 크레이트이므로 접근 권한이 없습니다. `parse_score`의 반환값으로 범위 동작을 검사합니다.

??? question "Q3. assert_eq!(parse_score(\"100\"), Ok(100))에서 어느 쪽이 실제값인가요?"
    ??? success "정답과 해설"
        왼쪽 `parse_score("100")`의 평가 결과가 실제값입니다. 오른쪽 `Ok(100)`은 기대값입니다.

??? question "Q4. is_err()만으로 101이 범위 오류인지 확인할 수 있나요?"
    ??? success "정답과 해설"
        `is_err()`는 오류 종류를 묻지 않습니다. `Err(ScoreError::OutOfRange(101))`과 비교하면 변형과 값까지 확인할 수 있습니다.

??? question "Q5. 이 라이브러리의 문서 코드 블록만 시험하려면 어떤 옵션을 붙이나요?"
    ??? success "정답과 해설"
        `cargo test --doc`을 사용합니다. rustdoc이 각 예제에서 사용하는 공개 이름과 단언문을 검사합니다.

## 한 장 요약

- 단위 테스트는 내부 규칙에 가까이 두고 정상값, 오류, 경계를 검증합니다.
- 통합 테스트는 외부 크레이트의 관점에서 공개 함수의 계약을 확인합니다.
- `///`의 문서 예제가 실제 호출처럼 동작하는지 실행해 봅니다.
- [15강 CLI 종합 프로젝트](word-frequency-cli.md)에서 같은 검증 방식으로 실행 파일의 표준 출력과 종료 상태를 확인합니다.

## 더 읽기

- [Rust Book · 테스트 구성](https://doc.rust-lang.org/book/ch11-03-test-organization.html)
- [Cargo Book · cargo test](https://doc.rust-lang.org/cargo/commands/cargo-test.html)
- [rustdoc Book · 문서 테스트](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html)
