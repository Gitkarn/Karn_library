# 15. 병렬 파일 분석기

예상 소요 75분 · 선행 지식 [중급 15강 CLI 종합 프로젝트](../rust-intermediate/word-frequency-cli.md), [심화 05강 스레드](threads.md), [심화 14강 최적화](optimization.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    제한된 작업자에게 파일을 나눠 주고, 모두 합류한 뒤 결과를 입력 순서대로 내보냅니다.

## 이번 강의의 목표

- 표준 라이브러리만 사용해 UTF-8 파일의 바이트·줄·단어 수를 센다.
- 파일 수와 상한으로 스레드 수를 제한하고, 실패하더라도 만든 스레드를 합류시킨다.
- 병렬·순차 구현의 출력과 오류 처리 경로를 재현한다.

## 먼저 예측해 보기

빈 파일의 읽기가 가장 먼저 끝나면 화면에서도 맨 위에 출력할까요? 둘째 파일을 열 수 없으면 먼저 읽은 파일의 통계는 어떻게 할까요?

## 이론 1. 파일 하나의 의미부터 정하기

`read_to_string`으로 파일 전체를 읽습니다. 읽기 오류와 잘못된 UTF-8은 파일 경로를 붙인 I/O 오류로 돌려줍니다. `len`은 UTF-8 바이트 수를 세고, `lines`는 LF 또는 CRLF로 나눈 줄을 셉니다. 마지막 줄의 종결 개행은 별도의 빈 줄을 만들지 않습니다. `split_whitespace`의 유니코드 공백을 구분자로 사용한 각 조각을 단어로 셉니다. 빈 파일도 결과 한 줄을 만들며 통계는 모두 0입니다.

순차·병렬 모두 analyze를 호출합니다. 같은 입력으로 비교하며 파일이 실행 사이에 바뀌면 결과도 달라질 수 있습니다.

```rust
--8<-- "examples/rust-advanced/parallel-file-analyzer/support/analyzer.rs:analyze"
```

!!! warning "흔한 오해"
    단어는 여기서 공백 사이의 조각입니다. 한글 문자를 바이트 하나로 세거나 구두점을 따로 제거하지 않습니다.

## 이론 2. 수량이 제한된 scoped 작업자

작업자 수의 기본값은 `available_parallelism`이 제공하는 추정치이며, 얻지 못하면 1을 씁니다. 사용자는 `--workers N`으로 양의 정수를 지정할 수 있습니다. 파일 수와 요청 수, 상한 8 중 최솟값만큼 작업자를 시작합니다. 파일 목록이 비면 내부 함수는 스레드 없이 빈 결과를 반환하고, CLI에서는 입력 사용법을 보여 줍니다.

작업자 3개라면 첫 작업자는 인덱스 0, 3, 6을 맡습니다. `thread::scope`에서는 원본 경로 목록을 빌리고 각자 결과 벡터를 반환합니다. 파일 크기에 따라 작업량은 달라집니다.

```rust
--8<-- "examples/rust-advanced/parallel-file-analyzer/support/analyzer.rs:worker_limit"
```

!!! warning "흔한 오해"
    논리 CPU 개수는 I/O 처리량의 보장이 아닙니다. 이 구현은 파일을 한 번에 읽으므로 동시에 읽는 파일 수가 메모리 사용에도 영향을 줍니다.

## 이론 3. 오류와 출력의 순서를 분리하기

작업자가 stdout에 직접 쓰지 않고 자기 인덱스와 읽기 결과를 돌려줍니다. 실행 스레드를 만들 수 없으면 추가 시작을 멈추고 이미 시작한 작업자를 합류시킵니다. 작업자 패닉은 join의 실패로 수집합니다. 일반 파일 오류가 있어도 각 작업자는 배정된 읽기를 마칩니다.

합류 뒤 인덱스로 정렬한 결과를 `Result<Vec<_>>`로 모으면 입력 순서에서 첫 파일 오류를 선택합니다. CLI는 분석 전체가 성공한 뒤에만 출력 루프를 시작합니다. 경로가 반복돼도 각각 한 항목으로 유지합니다. 입력 실패 시 stdout에는 분석 결과가 없고 stderr에 진단을 쓰며 상태 1로 종료합니다.

```rust
--8<-- "examples/rust-advanced/parallel-file-analyzer/demo.rs:publish"
```

!!! warning "흔한 오해"
    결정적 출력은 실행이 매번 같은 순서로 끝난다는 뜻이 아닙니다. 읽기 결과의 인덱스로 순서를 복원합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

한 열짜리 UTF-8 CSV 세 개를 순서대로 전달합니다. 내용은 텍스트로 읽습니다.

```bash
mkdir -p target
analyzer=examples/rust-advanced/parallel-file-analyzer
rustc --edition 2024 -D warnings "$analyzer/demo.rs" -o target/analyzer
set -- "$analyzer/fixtures/beta.csv" "$analyzer/fixtures/empty.csv" "$analyzer/fixtures/alpha.csv"
./target/analyzer --workers 2 "$@" > target/parallel.txt
./target/analyzer --sequential "$@" > target/sequential.txt
diff -u target/sequential.txt target/parallel.txt
cat target/parallel.txt
```

```text
--8<-- "examples/rust-advanced/parallel-file-analyzer/demo.expected"
```

두 출력이 일치하면 diff는 조용히 종료합니다. `./target/analyzer "$1" "$analyzer/fixtures/missing.txt"`로 오류를 확인합니다. stderr에 경로가 나오고 stdout은 비며 상태 1로 종료합니다.

```rust
--8<-- "examples/rust-advanced/parallel-file-analyzer/support/analyzer.rs:parallel"
```

## 직접 해 보기

시작 파일을 복사하고 `#[path = "support/analyzer.rs"] mod analyzer;`를 추가합니다. 순차 기준을 만들고 병렬 결과 전체를 비교한 뒤, 사라진 파일이 끼어 있을 때의 반환값을 확인합니다.

```bash
mkdir -p target/analyzer-practice
cp examples/rust-advanced/parallel-file-analyzer/practice_starter.rs target/analyzer-practice/main.rs
cp -R examples/rust-advanced/parallel-file-analyzer/support target/analyzer-practice/
```

```rust
--8<-- "examples/rust-advanced/parallel-file-analyzer/practice_starter.rs"
```

### 1단계 · 입력 순서와 순차 기준 결정하기

두 파일을 읽되 첫 파일을 세 번째에 반복해서 넣습니다. 먼저 순차 함수를 실행해 레코드 개수와 각 파일의 단어 수를 확인합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/parallel-file-analyzer/practice_solution.rs:input"
    ```

    중복 경로가 하나의 결과로 합쳐지면 안 됩니다. 두 파일의 단어 수는 같지만 바이트와 줄 수가 다르므로 이후 전체 레코드도 비교합니다.

### 2단계 · 작업자 수를 바꿔 병렬 결과 비교하기

작업자 요청을 1, 2, 100으로 바꿉니다. 각각 순차 벡터와 같은 내용, 같은 순서를 반환하는지 확인합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/parallel-file-analyzer/practice_solution.rs:compare"
    ```

    요청 100도 파일이 세 개면 작업자 세 개를 초과하지 않습니다. 위치가 다른 동일 경로도 통계가 같고 두 행에 유지됩니다.

### 3단계 · 누락된 파일의 종료 경로 확인하기

정상 파일과 누락 파일을 함께 전달합니다. 합류가 끝난 뒤 전체 호출이 I/O 오류를 반환하는지 검사합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-advanced/parallel-file-analyzer/practice_solution.rs:reject"
    ```

    호출부가 완전한 벡터를 받아야 출력 루프를 시작하도록 하면 입력 오류일 때 부분 성공을 표시하는 일이 없습니다.

```bash
rustc --edition 2024 -D warnings target/analyzer-practice/main.rs -o target/analyzer-practice/run
./target/analyzer-practice/run
```

```text
--8<-- "examples/rust-advanced/parallel-file-analyzer/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. 파일 두 개에 작업자 100개를 요청하면 몇 개가 실행되나요?"
    ??? success "정답과 해설"
        두 개입니다. 파일 수, 양의 요청 수, 프로그램 한도 8의 최솟값을 사용합니다.

??? question "Q2. UTF-8 파일의 글자 수와 출력 바이트 수가 같은가요?"
    ??? success "정답과 해설"
        한글처럼 UTF-8의 여러 바이트를 사용하는 문자가 있으므로 다를 수 있습니다. 이 도구는 파일을 읽은 바이트 길이를 출력합니다.

??? question "Q3. 빈 파일에는 결과 행이 생기나요?"
    ??? success "정답과 해설"
        바이트·줄·단어가 모두 0인 행이 생깁니다. 경로 하나마다 행 하나라는 계약을 유지합니다.

??? question "Q4. 병렬 출력이 입력 순서를 유지하는 방법은 무엇인가요?"
    ??? success "정답과 해설"
        작업자가 가져온 인덱스가 각 결과에 남아 있습니다. 부모가 합류 뒤 이를 기준으로 정렬하고 입력 경로와 결과를 짝짓습니다.

??? question "Q5. 읽기 오류가 여러 개라면 어느 경로를 보고하나요?"
    ??? success "정답과 해설"
        스레드 시작과 합류가 정상 완료된 경우, 입력 순서에서 처음 실패한 파일을 보고합니다. 완료가 빠른 작업자가 오류 선택을 좌우하지 않습니다.

`quiz_check.rs`는 스레드 상한, UTF-8 통계, 빈 파일, 순서 일치, 첫 오류 선택을 확인합니다. 통합 검사는 두 모드의 표준 출력을 비교하고, 없는 파일과 잘못된 UTF-8이 표준 출력 없이 상태 1로 종료되는지도 확인합니다.

## 한 장 요약

- 개별 파일을 읽는 함수를 공통으로 두어 병렬 구현을 순차 기준과 대조합니다.
- 작업자 수를 제한하고 합류를 마친 뒤 통계나 오류를 입력 순서로 결정합니다.
- [Rust 심화 학습 경로](index.md#학습-경로)에서 선수 강의와 확인 명령을 다시 찾아갈 수 있습니다.

## 더 읽기

- [표준 라이브러리 · read_to_string](https://doc.rust-lang.org/std/fs/fn.read_to_string.html)
- [표준 라이브러리 · split_whitespace](https://doc.rust-lang.org/std/primitive.str.html#method.split_whitespace)
- [표준 라이브러리 · thread::scope](https://doc.rust-lang.org/std/thread/fn.scope.html)
- [표준 라이브러리 · Builder::spawn_scoped](https://doc.rust-lang.org/std/thread/struct.Builder.html#method.spawn_scoped)
- [표준 라이브러리 · available_parallelism](https://doc.rust-lang.org/std/thread/fn.available_parallelism.html)
