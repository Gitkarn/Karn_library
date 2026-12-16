# 00. 설치와 cargo 첫 실행

!!! abstract "이 강의의 핵심 한 줄"
    Rust 프로그램은 먼저 **컴파일**해 실행 파일로 만든 뒤 실행한다. `rustup`으로 도구를 설치하고, `cargo`가 프로젝트 만들기·컴파일·실행을 맡는다.

예상 소요 30분 · 선행 지식 없음(터미널을 처음 써도 됩니다) · 확인한 버전 Rust 1.100(에디션 2024는 1.85 이상)

## 이번 강의의 목표

- 터미널에서 `rustc --version`과 `cargo --version`으로 설치를 확인한다.
- `cargo new`와 `cargo run`으로 첫 프로그램을 만들어 실행하고 출력의 각 줄을 읽는다.
- `Cargo.toml`, `src/main.rs`, `target`이 무엇인지 구분한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
fn main() {
    println!("Hello, world!");
}
```

화면에 무엇이 나올까요? `println!`의 `!`는 무슨 뜻일까요? 예시에서 확인하세요.

## 이론 1. 컴파일하는 언어와 세 가지 도구

**소스 코드**(`.rs` 파일)는 컴퓨터가 바로 실행하지 못합니다. **컴파일러**가 소스를 읽어 컴퓨터가 실행할 수 있는 **실행 파일**로 번역하고(**컴파일**), 그 실행 파일을 실행합니다. Rust의 컴파일러는 `rustc`입니다. 컴파일러는 번역하면서 타입이 맞지 않는 곳, 값을 잘못 다루는 곳도 찾아내 줍니다. 그래서 많은 오류를 실행하기 전에 알게 됩니다.

도구는 세 가지가 함께 설치됩니다.

| 도구 | 하는 일 |
|---|---|
| `rustup` | 설치 관리자. 버전을 설치·갱신한다 |
| `rustc` | 컴파일러. 소스를 실행 파일로 번역한다 |
| `cargo` | 빌드 도구. 프로젝트 만들기, 컴파일, 실행을 맡는다 |

보통은 `cargo`를 부르면 `cargo`가 알맞은 옵션을 붙여 `rustc`를 대신 부릅니다.

!!! warning "흔한 오해"
    `cargo`를 컴파일러로 착각하기 쉽습니다. 번역은 `rustc`가 하고 `cargo`는 그것을 불러 주는 도구입니다. 컴파일 오류 메시지도 `rustc`가 만듭니다.

## 이론 2. 터미널과 설치 확인

**터미널**은 글자로 명령을 입력해 컴퓨터를 다루는 창입니다(Windows는 PowerShell, macOS는 터미널 앱). 필요한 명령은 다음뿐이고 macOS·Linux 셸과 PowerShell에서 같은 이름으로 동작합니다.

- `pwd`는 지금 폴더를, `ls`는 그 안의 파일과 폴더를 보여 준다.
- `mkdir 이름`은 새 폴더를 만들고, `cd 이름`은 그 폴더로 들어간다(`cd ..`는 한 단계 위로).

설치 명령은 운영체제마다 다르고 바뀔 수 있어 옮기지 않았습니다. 공식 안내([Rust 설치 페이지](https://www.rust-lang.org/tools/install), [The Rust Book의 설치 안내](https://doc.rust-lang.org/book/ch01-01-installation.html))를 따르세요. 링커(컴파일 결과를 실행 파일로 묶는 프로그램) 안내도 거기에 있습니다. 설치가 끝나면 **새 터미널 창**을 열어 확인합니다.

```bash
rustc --version
cargo --version
```

`rustc 1.100.1 (...)`처럼 버전이 나오면 성공입니다. 이 과정은 에디션 2024라서 1.85 이상이어야 하고, 낮으면 `rustup update`로 올립니다.

!!! warning "흔한 오해"
    설치 직후 "명령을 찾을 수 없다"가 나오면 설치가 실패했다고 생각하기 쉽습니다. 설치가 명령을 찾는 위치 목록(PATH)을 바꾸는데, 이미 열려 있던 터미널은 옛 목록을 쓰기 때문인 경우가 많습니다. 터미널을 새로 열어 확인하세요.

## 이론 3. cargo로 만들고 실행하기

연습 프로젝트는 저장소 밖의 새 폴더에 만듭니다.

```bash
mkdir rust-practice
cd rust-practice
cargo new hello
cd hello
cargo run
```

`cargo new hello`는 `hello` 폴더에 다음을 만듭니다.

- `Cargo.toml`: 이름, 버전, **에디션**(언어 규칙의 시기별 묶음, 여기서는 `"2024"`), 쓸 라이브러리를 적는 설정 파일.
- `src/main.rs`: 소스 코드. 처음부터 "Hello, world!"를 출력하는 코드가 들어 있다.

`cargo run`이 끝나면 `target` 폴더(컴파일 결과물)가 생기고, 처음 컴파일하면 `Cargo.lock`(쓴 라이브러리 버전 기록)도 생깁니다. 출력은 이렇게 읽습니다(경로는 사람마다 다릅니다).

```text
   Compiling hello v0.1.0 (/path/to/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.26s
     Running `target/debug/hello`
Hello, world!
```

`Compiling`은 `rustc`를 부른다는 뜻, `Finished`는 컴파일 성공이며 `dev`는 빨리 컴파일하고 최적화하지 않는 기본 설정입니다. `Running`은 방금 만든 실행 파일을 실행한다는 뜻이고 맨 아래가 프로그램의 출력입니다. 소스를 고치지 않고 다시 `cargo run`을 하면 `Compiling` 줄이 없습니다.

`cargo build`는 컴파일만 합니다(실행 파일은 `target/debug/`). `cargo build --release`는 최적화해 컴파일해 `target/release/`에 둡니다. 컴파일은 느리고 실행은 보통 빠릅니다. `cargo check`는 오류만 검사하고 실행 파일은 만들지 않습니다.

컴파일 오류는 이렇게 보입니다. 첫 줄이 이유이고 `-->` 뒤가 파일:줄:칸 위치입니다. 마지막 줄은 컴파일이 실패했다는 뜻입니다.

```text
error: expected `;`, found `println`
 --> src/main.rs:2:30
  |
2 |     println!("Hello, world!")
  |                              ^ help: add `;` here

error: could not compile `hello` (bin "hello") due to 1 previous error
```

!!! warning "흔한 오해"
    코드를 고치고 저장하지 않은 채 `cargo run`을 하면 바뀐 코드가 실행된다고 생각하기 쉽습니다. `cargo`는 저장된 파일만 봅니다. 결과가 그대로라면 저장했는지, 출력에 `Compiling` 줄이 있었는지 확인하세요.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/install-and-cargo/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/install-and-cargo/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/install-and-cargo/demo.expected"
```

확인할 것: `fn main() { ... }`이 시작점이고 안의 문장을 위에서 아래로 실행하며 문장은 `;`로 끝납니다. `println!`의 `!`는 **매크로**를 부른다는 표시이고, 지금은 "한 줄 출력하고 줄을 바꾼다"로 읽으면 충분합니다. `{}` 자리에는 뒤의 값이 순서대로 들어가고, `{language}`처럼 이름을 쓰면 그 변수의 값이 들어갑니다. 중괄호 글자 자체는 `{{`와 `}}`로 씁니다. `let`은 다음 강의에서 배웁니다.

## 직접 해 보기

**자기소개 카드**를 완성해 봅니다. 뼈대의 `TODO`를 채우세요. 목표 출력은 `1.0 공개: 2015년`과 `10년 뒤: 2025년`입니다.

```rust
--8<-- "examples/rust/install-and-cargo/practice_starter.rs"
```

1. `let year = 2015;`를 만들고 `{year}`로 출력합니다.
2. `year + 10`을 `{}`로 출력합니다.
3. 도전: 같은 값을 `{}`와 `{year}` 두 방식으로 한 줄에 출력합니다.

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/install-and-cargo/practice_solution.rs"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/rust/install-and-cargo/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. `rustc`와 `cargo`의 관계로 맞는 것은?"
    A) 같은 프로그램이다  B) `cargo`가 번역하고 `rustc`는 실행한다  C) `rustc`가 번역하고 `cargo`가 그것을 불러 준다  D) `cargo`는 실행에 쓰지 않는다

    ??? success "정답과 해설"
        **C**. 컴파일은 `rustc`가 하고, `cargo`는 프로젝트 폴더를 보고 알맞은 옵션으로 `rustc`를 불러 줍니다.

??? question "Q2. 소스를 고치지 않고 `cargo run`을 두 번 연속 실행하면 두 번째 출력에는 무엇이 없을까요?"
    ??? success "정답과 해설"
        `Compiling` 줄이 없습니다. 최신 실행 파일이 이미 있어 다시 컴파일하지 않고 `Finished`와 `Running`만 나옵니다.

??? question "Q3. `println!(\"{} + {}\", 1, 2)`는 무엇을 출력할까요?"
    A) `{} + {}`  B) `1 + 2`  C) `3`  D) `1, 2`

    ??? success "정답과 해설"
        **B**. 따옴표 안의 `+`는 그냥 글자이고, 두 `{}`에 `1`과 `2`가 순서대로 들어갑니다. 합 `3`은 `println!("{}", 1 + 2)`처럼 식을 값으로 넣어야 나옵니다.

??? question "Q4. 설치 직후 `rustc --version`이 \"명령을 찾을 수 없다\"고 합니다. 가장 먼저 해 볼 일은?"
    ??? success "정답과 해설"
        열려 있던 터미널을 닫고 새 터미널에서 다시 실행합니다. 설치가 바꾼 PATH가 이미 열린 터미널에는 반영되지 않았을 수 있습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 컴파일러(`rustc`)가 소스를 실행 파일로 번역하고 그다음 실행한다.
    2. `rustup`은 설치 관리자, `rustc`는 컴파일러, `cargo`는 `rustc`를 불러 주는 빌드 도구다.
    3. `cargo new 이름`은 `Cargo.toml`과 `src/main.rs`를 만들고, `cargo run`은 필요하면 컴파일하고 실행한다.
    4. `cargo run` 출력은 `Compiling`, `Finished`, `Running` 다음에 프로그램의 출력이 온다.
    5. `println!("{}", 값)`의 `{}`에 값이 순서대로 들어가고 `{이름}`은 변수 값을 쓴다.

!!! failure "가장 흔한 실수 3가지"
    - 설치 직후 열려 있던 터미널에서 명령을 찾지 못한다.
    - `Cargo.toml`이 없는 폴더에서 `cargo run`을 실행한다.
    - 고친 파일을 저장하지 않고 실행해 옛 결과를 본다.

다음 강의: **01. 값, 변수, 타입**

## 더 읽기

- [The Rust Programming Language: 설치](https://doc.rust-lang.org/book/ch01-01-installation.html)
- [The Rust Programming Language: Hello, World!](https://doc.rust-lang.org/book/ch01-02-hello-world.html)
- [The Rust Programming Language: Hello, Cargo!](https://doc.rust-lang.org/book/ch01-03-hello-cargo.html)
