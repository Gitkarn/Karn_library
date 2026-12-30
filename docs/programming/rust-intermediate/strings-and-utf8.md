# 10. 문자열 UTF-8

예상 소요 45분 · 선행 지식 [입문 04강 참조와 빌림](../rust/references-and-borrowing.md), [입문 07강 컬렉션과 문자열](../rust/collections-and-strings.md), [08강 Iterator](iterators.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    바이트 예산 안에 끝나는 마지막 유니코드 스칼라 경계를 찾아 `get`으로 접두사를 빌립니다.

## 이번 강의의 목표

- ASCII, 한글, 결합 문자의 바이트 수, 유니코드 스칼라 수, 보이는 글자 단위를 구분한다.
- `char_indices()`가 내놓는 바이트 위치와 `len_utf8()`로 유효한 슬라이스 경계를 찾는다.
- `get(..end)`로 접두사를 얻고, 빈 입력과 제한이 경계의 중간이거나 전체 길이를 넘는 경우를 검사한다.

## 먼저 예측해 보기

`"A한e\u{0301}"`의 결합 악센트는 `e`에 붙습니다. 보통 `A`, `한`, `é` 세 글자로 읽힙니다. `len()`은 얼마일까요? 앞의 2바이트를 빌릴 수 있을까요?

## 이론 1. 바이트, 스칼라, 보이는 글자

`String`과 `&str`은 유효한 UTF-8을 다룹니다. `len()`은 바이트 수입니다. `chars()`의 `char` 하나는 1~4바이트로 인코딩되는 유니코드 스칼라입니다. 여러 스칼라가 한 글자로 보일 수 있어 확장 자소 군집(extended grapheme cluster) 같은 분할 기준으로 글자 단위를 구합니다.

| 문자열 리터럴 | 바이트 수 | 스칼라 수 | 이 예의 확장 자소 군집 수 |
|---|---:|---:|---:|
| `"A"` | 1 | 1 | 1 |
| `"한"` | 3 | 1 | 1 |
| `"e\u{0301}"` | 3 | 2 | 1 |
| `"A한e\u{0301}"` | 7 | 4 | 3 |

```rust
--8<-- "examples/rust-intermediate/strings-and-utf8/demo.rs:units"
```

!!! warning "흔한 오해"
    결합 악센트는 별도 스칼라이므로 `"e\u{0301}".chars().count()`는 2입니다. 자소 군집의 분할 규칙은 아래 유니코드 표준을 참고합니다.

## 이론 2. char_indices로 바이트 위치 읽기

`char_indices()`는 스칼라마다 `(바이트 시작 위치, char)`를 제공합니다. `ch.len_utf8()`을 시작 위치에 더하면 해당 스칼라를 포함하는 슬라이스의 끝 위치를 얻습니다.

```rust
--8<-- "examples/rust-intermediate/strings-and-utf8/demo.rs:boundaries"
```

| 스칼라 | 시작 위치 | 포함하려는 바이트 범위 | 다음 경계 |
|---|---:|---|---:|
| `A` | 0 | `0..1` | 1 |
| `한` | 1 | `1..4` | 4 |
| `e` | 4 | `4..5` | 5 |
| 결합 악센트 | 5 | `5..7` | 7 |

!!! warning "흔한 오해"
    `chars().enumerate()`의 번호는 0, 1, 2, 3입니다. 여기서 `e`의 바이트 위치 4를 얻으려면 `char_indices()`를 사용합니다. 마지막 경계 7은 전체 길이이며, 다음 스칼라의 시작으로 반환되지는 않습니다.

## 이론 3. 제한 안에서 가장 긴 UTF-8 접두사

끝 위치를 0으로 두고 스칼라 끝을 차례로 확인합니다. 제한 이내면 `end`를 갱신하고, 넘으면 순회를 멈춥니다.

```rust
--8<-- "examples/rust-intermediate/strings-and-utf8/demo.rs:prefix"
```

`end`는 0 또는 스칼라의 끝이므로 `get(..end)`는 항상 `Some(&str)`입니다. 제한이 2면 다음 경계 4를 포함할 수 없어 `"A"`가 남습니다. 반환값은 새 할당 없이 입력에서 빌립니다.

!!! warning "흔한 오해"
    UTF-8 경계와 자소 군집 경계는 다를 수 있습니다. 제한이 6이면 `e`는 들어가지만 결합 악센트는 빠져 `"A한e"`가 됩니다. 화면에서 한 글자로 묶이는 단위까지 보존하려면 자소 군집의 끝을 기준으로 삼아야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/strings-and-utf8/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/strings-and-utf8/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/strings-and-utf8/demo.expected"
```

디버그 출력의 `\u{301}`은 예제의 `\u{0301}`과 같은 스칼라를 뜻합니다.

### 잘못된 바이트 경계로 실패하고 복구하기

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/strings-and-utf8/slice_mid_scalar.rs --out-dir target
./target/slice_mid_scalar
```

```rust
--8<-- "examples/rust-intermediate/strings-and-utf8/slice_mid_scalar.rs"
```

바이트 위치 2에서 `한`의 3바이트 표현을 자르려 하므로 실행 중 패닉이 발생합니다.

```text
--8<-- "examples/rust-intermediate/strings-and-utf8/slice_mid_scalar.panic"
```

정확한 끝 위치를 검증하려면 `get`을 씁니다. 요청 위치가 스칼라 중간이거나 전체 길이를 넘으면 `None`입니다. 허용량만 주어졌다면 앞의 접두사 함수로 그 이하에서 가장 긴 문자열을 구합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/strings-and-utf8/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/strings-and-utf8/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/strings-and-utf8/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/strings-and-utf8/practice_starter.rs`를 `target/practice.rs`로 복사합니다.

```rust
--8<-- "examples/rust-intermediate/strings-and-utf8/practice_starter.rs"
```

### 1단계 · 비슷하게 보이는 두 표기 비교하기

`"é"`와 `"e\u{0301}"`의 바이트 수와 스칼라 수를 각각 출력합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/strings-and-utf8/practice_solution.rs:units"
    ```

    첫 표기는 2바이트에 한 스칼라입니다. 두 번째는 `e`의 1바이트와 결합 악센트의 2바이트를 합해 3바이트에 두 스칼라입니다. 둘 다 한 자소 군집으로 분할됩니다.

### 2단계 · 예산 안에서 잘리는 위치 계산하기

`prefix_within_bytes(text: &str, max_bytes: usize) -> &str`를 작성합니다. 다음 스칼라를 전부 포함할 수 있는 경우에만 끝 위치를 갱신합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/strings-and-utf8/practice_solution.rs:prefix"
    ```

    `offset + ch.len_utf8()`은 지금 스칼라를 포함할 때 필요한 바이트 수입니다. `get(..end)`의 제외 범위 끝이 그 위치를 가리킵니다.

### 3단계 · 빈 입력과 여러 제한 검사하기

빈 문자열과 제한 0을 각각 테스트합니다. `"A한e\u{0301}"`는 제한 2, 4, 6, 20에서 검사합니다. 슬라이스 경계를 직접 확인하는 `get`의 결과와도 비교합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/strings-and-utf8/practice_solution.rs:cases"
    ```

    2와 6은 스칼라 중간, 4는 정확한 경계입니다. 20은 7바이트인 전체 문자열을 담을 수 있습니다. 따라서 `mixed.get(..20)`은 `None`이지만 `prefix_within_bytes(mixed, 20)`은 전체 문자열입니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/strings-and-utf8/practice_solution.rs --out-dir target
./target/practice_solution
```

편집한 파일도 같은 옵션으로 빌드하고 `./target/practice`를 실행해 출력을 비교합니다.

```text
--8<-- "examples/rust-intermediate/strings-and-utf8/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. A한의 바이트 수와 스칼라 수는 각각 얼마인가요?"
    ASCII와 이 한글 음절의 UTF-8 폭을 더합니다.

    ??? success "정답과 해설"
        `A`는 1바이트, `한`은 3바이트이므로 4바이트입니다. `chars().count()`는 2를 반환합니다.

??? question "Q2. e와 결합 악센트가 보통 한 글자로 보이는데 왜 chars().count()는 2인가요?"
    ??? success "정답과 해설"
        `e`와 결합 악센트는 두 스칼라입니다. 두 스칼라가 같은 자소 군집에 속해 화면에서는 하나로 인식될 수 있습니다.

??? question "Q3. A한e에서 e의 char_indices 바이트 위치는 얼마인가요?"
    앞선 두 스칼라의 바이트 폭을 기준으로 계산합니다.

    ??? success "정답과 해설"
        4입니다. `A`와 `한`이 합쳐 4바이트를 차지하며, `e`는 세 번째 스칼라입니다.

??? question "Q4. A한에 get(..2)를 호출한 결과와 2바이트 제한 접두사는 각각 무엇인가요?"
    정확한 위치와 최대 허용량은 서로 다른 요청입니다.

    ??? success "정답과 해설"
        `get(..2)`는 위치 2가 `한`의 중간이라 `None`입니다. 접두사 함수는 2 이하의 마지막 유효 경계를 선택하므로 `"A"`를 반환합니다.

??? question "Q5. 빈 입력에 제한이 100이면 접두사의 길이는 얼마인가요?"
    반복자에서 꺼낼 스칼라가 없습니다.

    ??? success "정답과 해설"
        0입니다. `end`는 초깃값 0을 유지하고 `get(..0)`은 빈 슬라이스를 반환합니다.

## 한 장 요약

- `len()`은 바이트를, `chars()`는 스칼라를 다룹니다. 결합 문자는 여러 스칼라가 한 자소 군집을 이루는 예입니다.
- `char_indices()`의 시작 위치와 `len_utf8()`을 더해 스칼라 끝을 찾고, 예산을 넘지 않는 마지막 끝을 `get`에 전달합니다.
- 다음 11강 사용자 정의 오류는 집필 예정입니다. [중급 학습 경로](index.md#학습-경로)에서 이후 내용을 확인할 수 있습니다.

## 더 읽기

- [The Rust Programming Language · UTF-8 문자열 저장하기](https://doc.rust-lang.org/book/ch08-02-strings.html)
- [표준 라이브러리 · char의 유니코드 스칼라 값](https://doc.rust-lang.org/std/primitive.char.html)
- [표준 라이브러리 · str::char_indices](https://doc.rust-lang.org/std/primitive.str.html#method.char_indices)
- [표준 라이브러리 · str::get](https://doc.rust-lang.org/std/primitive.str.html#method.get)
- [유니코드 표준 부속서 29 · 자소 군집 경계](https://www.unicode.org/reports/tr29/#Grapheme_Cluster_Boundaries)
