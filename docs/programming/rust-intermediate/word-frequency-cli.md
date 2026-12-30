# 15. CLI 종합 프로젝트

예상 소요 70분 · 선행 지식 [08강 Iterator](iterators.md), [09강 컬렉션 성능](collection-performance.md), [10강 문자열 UTF-8](strings-and-utf8.md), [11강 사용자 정의 오류](custom-errors.md), [14강 테스트·문서화](testing-and-documentation.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    UTF-8 파일 읽기와 입출력을 실행 파일에 두고, 단어를 세고 정렬하는 순수 로직을 라이브러리에 두어 따로 검증합니다.

## 이번 강의의 목표

- 경로 하나를 받아 파일을 읽고 올바른 UTF-8인지 검사한다.
- 문자 단위로 토큰을 나누고 빈도를 세어, 동률까지 일관된 순서로 출력한다.
- 실제 실행 파일을 호출해 성공과 오류의 종료 상태, 표준 출력, 표준 오류를 검사한다.

## 먼저 예측해 보기

`Rust, RUST! 한글 42 kiwi`를 입력하면 어떤 키가 나올까요? 동률인 키의 순서는 어떻게 정하고, 입력 파일이 없으면 무엇을 출력할까요?

## 이론 1. 파일 경로와 UTF-8 본문 처리하기

```rust
--8<-- "examples/rust-intermediate/word-frequency-cli/src/main.rs:read"
```

`src/main.rs`에서 `args_os().skip(1)`로 프로그램 이름에 해당하는 첫 항목을 건너뛰고 경로 하나를 받습니다. `PathBuf`가 경로의 운영체제 형식을 보존합니다.

`fs::read`에 실패하면 경로와 I/O 오류를 담습니다. 읽기에 성공한 바이트 벡터는 `String::from_utf8`에 넘기고, UTF-8이 잘못됐으면 별도 메시지를 냅니다. `?`는 읽기 오류를 즉시 반환하므로 없는 파일을 빈 문자열로 처리하는 일이 없습니다.

!!! warning "흔한 오해"
    경로에 허용되는 문자와 파일 내용의 인코딩은 별개입니다. 파일을 통째로 읽는 이 예제는 작은 텍스트를 대상으로 하며, 큰 파일에서는 입력과 집계에 필요한 메모리를 고려해야 합니다.

## 이론 2. 단어를 나누고 빈도와 동률 정렬하기

```rust
--8<-- "examples/rust-intermediate/word-frequency-cli/src/lib.rs:count"
```

이 프로젝트에서 단어는 `char::is_alphanumeric`이 참인 문자가 연속하는 구간입니다. 구두점, 공백, 숫자도 문자도 아닌 기호는 구분자가 되며 빈 토큰은 건너뜁니다. `to_ascii_lowercase`로 ASCII 영문 대소문자를 통일합니다. 한글과 숫자도 토큰에 포함됩니다.

```rust
--8<-- "examples/rust-intermediate/word-frequency-cli/src/lib.rs:sort"
```

`HashMap`의 반복 순서에 기대지 않고 항목을 벡터에 담아 정렬합니다. `right_count.cmp(left_count)`는 큰 빈도를 앞으로 보냅니다. 같으면 `left_word.cmp(right_word)`로 문자열 순서가 앞선 단어를 먼저 둡니다.

!!! warning "흔한 오해"
    이 분리 규칙은 자연어 형태소 분석이나 로캘별 사전순을 구현하지 않습니다. ASCII 밖의 대소문자 변환과 유니코드 정규화를 수행하지 않아 `É`와 `é`를 서로 다른 키로 세고, `e` 뒤의 결합 악센트 U+0301은 구분자로 봅니다.

## 이론 3. 출력 채널과 종료 상태 검증하기

```rust
--8<-- "examples/rust-intermediate/word-frequency-cli/tests/cli.rs:success"
```

`main`은 집계 행을 표준 출력에 `빈도<TAB>단어` 형식으로 씁니다. 읽기, 인자 또는 출력 오류는 표준 오류에 전달하고 실패 상태를 반환합니다. 빈 파일은 정상 입력이므로 종료 상태는 성공이며 출력 행은 없습니다.

통합 테스트는 Cargo가 제공하는 `CARGO_BIN_EXE_word-frequency`로 바이너리를 찾고 `Command`로 실행합니다. `Output`에서 종료 상태와 두 출력 스트림을 따로 확인합니다. 실패 테스트는 운영체제마다 달라질 수 있는 오류 설명 대신 프로그램이 만드는 진단의 앞부분과 파일 이름을 확인합니다.

!!! warning "흔한 오해"
    라이브러리 테스트가 단어 빈도 계산을 검증해도 실제 파일 열기와 출력 채널은 다루지 않습니다. 실행 파일을 호출하는 테스트에서 그 경계를 확인합니다.

## 예시 따라가기

저장소 루트에서 실행합니다. `--` 뒤의 인자는 Cargo가 실행하는 프로그램에 전달됩니다.

```bash
project=examples/rust-intermediate/word-frequency-cli
cargo run --quiet --locked --manifest-path "$project/Cargo.toml" -- "$project/fixtures/sample.csv"
```

프로그램은 예시 CSV를 UTF-8 텍스트로 읽습니다. 출력에서 숫자와 단어 사이에는 탭 한 개가 있습니다.

```text
--8<-- "examples/rust-intermediate/word-frequency-cli/fixtures/sample.csv"
```

```text
--8<-- "examples/rust-intermediate/word-frequency-cli/fixtures/sample.expected"
```

### 파일 열기와 UTF-8 오류 재현하고 복구하기

Bash에서 두 오류를 재현합니다. 각 명령 직후 `$?`에서 종료 코드 1을 확인합니다.

```bash
scratch=$(mktemp -d)
cargo run --quiet --locked --manifest-path "$project/Cargo.toml" -- "$scratch/missing.txt"
printf 'exit=%s\n' "$?"
printf '\377' > "$scratch/input.txt"
cargo run --quiet --locked --manifest-path "$project/Cargo.toml" -- "$scratch/input.txt"
printf 'exit=%s\n' "$?"
```

첫 호출은 `cannot read`와 경로, 시스템 오류를 표준 오류에 출력합니다. 두 번째 호출은 `input is not valid UTF-8:`과 경로를 출력합니다. 두 경우 모두 빈도 행을 쓰기 전에 실패합니다. 존재하는 파일을 지정하거나 UTF-8 텍스트로 교체해 복구할 수 있습니다.

```bash
printf '한글 Rust RUST\n' > "$scratch/input.txt"
cargo run --quiet --locked --manifest-path "$project/Cargo.toml" -- "$scratch/input.txt"
printf 'exit=%s\n' "$?"
cargo test --locked --manifest-path "$project/Cargo.toml"
```

복구한 입력은 `rust` 2회, `한글` 1회를 출력하고 종료 코드 0을 반환합니다.

## 직접 해 보기

완성 프로젝트를 아래처럼 복사합니다. 시작할 때 `src/lib.rs`의 `count_words`와 `sort_counts` 본문, `src/main.rs`의 `run` 본문을 임시로 `todo!()`로 바꿉니다. 함수 시그니처와 테스트를 남기고 각 단계에서 본문을 채웁니다. 임시 본문의 미사용 인자 경고는 구현을 복원하면 사라집니다.

```bash
mkdir -p target
work=$(mktemp -d target/word-frequency.XXXXXX)
cp -R "$project"/{Cargo.toml,Cargo.lock,src,tests,fixtures} "$work/"
```

### 1단계 · UTF-8 단어 빈도 집계하기

문자와 숫자의 연속 구간을 나누고 빈 토큰을 건너뜁니다. 같은 ASCII 철자의 대소문자는 한 키로 세며, `HashMap::entry`를 사용해 처음 본 단어도 증가시킵니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/word-frequency-cli/src/lib.rs:count"
    ```

### 2단계 · 결과를 정렬하고 단위 테스트 통과시키기

빈도 내림차순, 단어 오름차순으로 정렬합니다. `cargo test --locked --manifest-path "$work/Cargo.toml" --lib`로 한글·ASCII·숫자가 섞인 입력, 빈 입력, 결합 문자를 검사합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/word-frequency-cli/src/lib.rs:sort"
    ```

### 3단계 · 파일과 출력 연결하고 오류 계약 검사하기

`run`에 인자 검사, 파일 읽기, 집계와 출력 호출을 넣습니다. `cargo test --locked --manifest-path "$work/Cargo.toml"`을 실행해 정상 입력과 없는 파일을 모두 검증하세요.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/word-frequency-cli/src/main.rs:run"
    ```

    아래 통합 테스트는 빈도 행이 없는 상태로 오류가 보고되는지 검사합니다.

    ```rust
    --8<-- "examples/rust-intermediate/word-frequency-cli/tests/cli.rs:missing"
    ```

## 확인 퀴즈

??? question "Q1. 입력 경로를 받는 데 args_os를 쓰는 이유는 무엇인가요?"
    ??? success "정답과 해설"
        파일 경로를 운영체제 형식으로 보존할 수 있습니다. 파일 내용의 UTF-8 검사는 읽고 난 바이트를 대상으로 따로 합니다.

??? question "Q2. Rust, RUST! 한글에서 어떤 키가 나오나요?"
    ??? success "정답과 해설"
        쉼표, 느낌표, 공백에서 토큰이 나뉩니다. ASCII 대소문자를 통일해 `rust`가 두 번, `한글`이 한 번 나옵니다.

??? question "Q3. 출현 횟수가 같으면 출력 순서는 어떻게 결정되나요?"
    ??? success "정답과 해설"
        `String::cmp`로 비교해 오름차순으로 출력합니다. 해시 맵에서 나온 반복 순서와 독립적입니다.

??? question "Q4. 파일이 없을 때 빈 파일과 같은 성공으로 끝나나요?"
    ??? success "정답과 해설"
        없는 파일은 파일 읽기 오류로 보고하고 실패 상태로 끝납니다. 빈 파일은 읽기에 성공하며, 단어가 없어서 출력 행이 없습니다.

??? question "Q5. 통합 테스트는 오류를 어디에서 확인하나요?"
    ??? success "정답과 해설"
        프로세스 종료 상태와 표준 오류를 확인합니다. 파일 읽기 실패에서는 표준 출력도 비어 있어야 합니다.

## 한 장 요약

- 경로와 본문 인코딩을 따로 처리하고 읽기·변환 오류에 경로를 포함합니다.
- 라이브러리에서 토큰을 세고 두 정렬 기준으로 반복 가능한 결과를 만듭니다.
- 실행 파일의 성공과 실패를 출력 채널 및 종료 상태로 검사합니다.
- [중급 복습](index.md#학습-경로) · [Rust 심화 시작](../rust-advanced/index.md)

## 더 읽기

- [표준 라이브러리 · args_os](https://doc.rust-lang.org/std/env/fn.args_os.html)
- [표준 라이브러리 · from_utf8](https://doc.rust-lang.org/std/string/struct.String.html#method.from_utf8)
- [표준 라이브러리 · is_alphanumeric](https://doc.rust-lang.org/std/primitive.char.html#method.is_alphanumeric)
- [Cargo Book · 통합 테스트와 실행 파일](https://doc.rust-lang.org/cargo/reference/cargo-targets.html#integration-tests)
