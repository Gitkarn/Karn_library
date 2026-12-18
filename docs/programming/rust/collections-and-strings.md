# 07. 컬렉션과 문자열

!!! abstract "이 강의의 핵심 한 줄"
    `Vec<T>`는 늘고 줄 수 있는 목록, `String`은 UTF-8 글자 모음, `HashMap<K, V>`는 키로 값을 찾는 표다. 범위 밖 `v[i]`는 패닉이고 `get`은 `Option`을 돌려주며, 원소를 빌린 읽기 참조를 나중에 쓰는 동안은 `push` 같은 수정이 막힌다.

예상 소요 45분 · 선행 지식 00~06강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- `Vec`에 `push`·`pop`하고 `get`과 `for`로 읽는다.
- `String`을 `.chars()`로 순회하고 `s[0]`이 안 되는 이유를 설명한다.
- `HashMap`의 `insert`·`get`·`entry().or_insert`로 개수를 세고 정렬해 출력한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
let mut v = vec![1, 2, 3];
let first = &v[0];
v.push(4);
println!("{first}");
```

컴파일될까요? 이론 1에서 확인하세요.

## 이론 1. Vec

**`Vec<T>`**(벡터)는 같은 타입 `T`의 값을 순서대로 담고 길이를 바꿀 수 있는 목록입니다. `vec![1, 2, 3]`으로 만들고, `let mut` 변수에서 `push(값)`은 끝에 더하고 `pop()`은 끝에서 꺼내 `Option<T>`로 돌려줍니다(비었으면 `None`).

원소는 `v[i]`로 읽습니다. 위치는 0부터인 `usize`이고, 길이 이상(범위 밖)이면 실행 중 패닉합니다(`index_out_of_bounds.rs`). 범위 밖일 수 있다면 `v.get(i)`를 쓰고, `Option<&T>`를 06강처럼 `match`나 `if let`으로 다룹니다. 순회는 `for x in &v`(읽기), `for x in &mut v`(각 `*x`를 고침), `for x in v`(벡터를 소비하므로 이후 `v`를 쓰면 `E0382`)입니다.

예측 문제는 `first`가 벡터의 원소를 빌렸는데 `push`가 `&mut`를 요구해서 `E0502`입니다. `push`가 원소를 다른 자리로 옮길 수 있어서, 읽기 참조(`&v[i]`, `for x in &v`)를 `push` 뒤에도 쓰는 경로에서는 막습니다. `for x in &v`는 반복을 계속하는 동안 `v`를 빌리고 있어서 루프 안의 `v.push`도 같은 오류입니다(`push_in_for_loop.rs`). 반대로 `push_then_break.rs`는 `push` 뒤에 원소 참조와 반복자를 더 쓰지 않으므로 컴파일됩니다(04강의 마지막 사용 규칙).

!!! warning "흔한 오해"
    읽기 참조라서 `push`와 상관없다고 여기기 쉽습니다. 막히는 것은 `push` 뒤에도 그 참조를 쓰기 때문이고, `i32`처럼 `Copy`인 원소를 `let first = v[0];`으로 복사해 두면 빌림이 아니라서 `push`할 수 있습니다.

## 이론 2. String과 글자

`String`은 소유하는 UTF-8 글자 모음이고, 늘릴 수 있어서 `push_str("조각")`은 문자열을, `push('글')`은 글자 하나(유니코드 스칼라 값 하나)를 덧붙입니다. 글자 하나는 UTF-8에서 1~4바이트라서 몇 번째 바이트가 몇 번째 글자인지 위치만으로 알 수 없습니다. 그래서 `s[0]`처럼 숫자로 글자를 고르는 인덱싱은 컴파일되지 않습니다(`E0277`, `index_string.rs`).

글자를 하나씩 다루려면 `.chars()`로 순회하고, i번째 글자는 `.chars().nth(i)`로 `Option<char>`를 얻습니다. 바이트 범위로 자르는 `&s[a..b]`는 04강처럼 범위 안이고 두 끝이 글자 사이일 때만 됩니다. `.chars()`가 주는 `char`는 유니코드 스칼라 값 하나입니다. 사람 눈에 한 글자인 `é`를 `e`와 결합 악센트(`U+0301`), 두 `char`로 쓴 문자열이면 `.len()`은 3, `.chars().count()`는 2입니다.

!!! warning "흔한 오해"
    `s.len()`이 글자 수일 것이라 기대하기 쉽습니다. `len()`은 바이트 수라서 모든 글자가 1바이트(ASCII)일 때만 글자 수와 같고, `chars().count()`도 사람이 세는 글자 수와 다를 수 있습니다.

## 이론 3. HashMap

`HashMap<K, V>`는 키 `K`로 값 `V`를 찾는 표입니다. 미리 가져와 있지 않아서 맨 위에 `use std::collections::HashMap;`을 씁니다. 키는 같은지 비교하고 해시할 수 있는 타입(정수, `String`, `&str` 등)이어야 합니다. `String`처럼 `Copy`가 아닌 키와 값은 넣을 때 소유권이 이동해서, `String` 키를 `insert`한 뒤 그 변수를 쓰면 `E0382`입니다(`use_after_insert.rs`).

- `insert(키, 값)`: 새 키면 `None`, 이미 있으면 값을 바꾸고 이전 값을 `Some(이전)`으로 돌려줍니다.
- `get(&키)`: 값의 참조를 `Option<&V>`로 돌려줍니다(없으면 `None`).
- `entry(키).or_insert(기본값)`: 키가 없을 때만 기본값을 넣고 값의 `&mut V`를 돌려줍니다. 그래서 `*map.entry(w).or_insert(0) += 1`로 개수를 셉니다.

해시맵의 순회 순서는 정해져 있지 않고 실행마다 다를 수 있으므로, 출력이 같아야 하면 `iter().collect()`로 `Vec`에 모아 정렬해 출력합니다.

!!! warning "흔한 오해"
    `insert`한 순서나 키 순서대로 나온다고 기대하기 쉽습니다. 그 순서에 기대는 출력은 실행마다 달라질 수 있습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/collections-and-strings/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/collections-and-strings/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/collections-and-strings/demo.expected"
```

확인할 것: `get(10)`은 `None`이고 `"안녕 Rust!"`는 바이트 12, 글자 8입니다. 단어 세기는 `or_insert(0)`가 준 `&mut`에 `+= 1`하고, `insert("a", 10)`은 이전 값 `Some(2)`를 돌려줍니다. `Vec<_>`의 `_`는 타입을 컴파일러가 채우라는 표시입니다.

## 직접 해 보기

**최댓값과 글자 세기**를 완성해 봅니다. 목표 출력은 `가장 큰 값: Some(9)`, `가장 큰 값: None`, 그리고 `a: 3`, `b: 1`, `n: 2`입니다. 맨 위의 `#![allow(unused)]`는 아직 쓰지 않는 값의 경고를 끕니다.

```rust
--8<-- "examples/rust/collections-and-strings/practice_starter.rs"
```

1. `largest`는 `let mut best = None;`로 시작해 더 큰 값을 만나면 `best = Some(n)`으로 바꾸고 `best`를 돌려줍니다.
2. `count_chars`에서 `text.chars()`의 `c`마다 `*counts.entry(c).or_insert(0) += 1;`을 부릅니다.
3. 도전: 비어 있는 `Vec`에서 `v[0]`과 `v.get(0)`은 각각 어떻게 될까요?

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/collections-and-strings/practice_solution.rs"
    ```

    실행 결과입니다. 비어 있는 벡터에서 `get(0)`은 `None`(마지막 줄)이고 `v[0]`은 실행 중 패닉입니다.

    ```text
    --8<-- "examples/rust/collections-and-strings/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 06강 복습: `let v = vec![1, 2, 3];`일 때 `if let Some(x) = v.get(5) { ... } else { ... }`에서 실행되는 갈래는?"
    ??? success "정답과 해설"
        `else`입니다. `get(5)`는 범위 밖이라 `None`이고 `Some(x)` 패턴에 맞지 않습니다.

??? question "Q2. 길이가 3인 `Vec`에서 `v[5]`를 읽으면?"
    A) 컴파일 오류  B) `None`  C) 실행 중 패닉  D) `0`

    ??? success "정답과 해설"
        **C**. 위치가 범위 안인지는 실행 중에 확인하고, 벗어나면 패닉합니다. `None`을 받으려면 `get`을 씁니다.

??? question "Q3. 벡터 `v`의 `&v[0]`을 `first`에 담고, `v.push(4)` 뒤에 `first`를 출력하면 오류 코드는?"
    ??? success "정답과 해설"
        `E0502`입니다. `first`가 `v`를 빌렸는데 `push` 뒤에도 쓰기 때문입니다.

??? question "Q4. 비어 있지 않은 `String` `s`에서 `s[0]`으로 첫 글자를 얻으려 하면 결과는? 첫 글자를 얻는 방법은?"
    ??? success "정답과 해설"
        `E0277`입니다. 글자 하나의 바이트 수가 달라 숫자 위치로 글자를 고를 수 없어서입니다. `s.chars().nth(0)`은 비어 있지 않은 문자열이면 `Some(첫 글자)`(`"hello"`는 `Some('h')`, `"가"`는 `Some('가')`)이고 빈 문자열이면 `None`입니다.

??? question "Q5. 키 타입이 `&str`인 해시맵에서 `m.insert(k, 1)` 다음에 같은 `k`로 `m.insert(k, 2)`를 부르면 돌려주는 값은?"
    A) `None`  B) `Some(1)`  C) `Some(2)`  D) 컴파일 오류

    ??? success "정답과 해설"
        **B**. 이미 있는 키라서 값을 `2`로 바꾸고 이전 값 `Some(1)`을 돌려줍니다(처음 넣을 때는 `None`). `&str`은 복사되어 `k`를 다시 쓸 수 있지만 `String` 키였다면 첫 `insert`에서 이동해 두 번째 호출이 `E0382`입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `Vec<T>`는 `push`로 늘리고 `pop`은 `Option<T>`를 돌려주며, 범위 밖 `v[i]`는 패닉이고 `get(i)`는 `None`이다.
    2. `for x in &v`는 읽기, `&mut v`는 수정, `v`는 소비다.
    3. 읽기 참조(`&v[i]`, `for x in &v`)를 `push` 뒤에도 쓰는 경로에서는 `E0502`다(반복을 계속하는 `for x in &v` 안의 `push` 포함).
    4. `String`은 UTF-8이라 `s[0]`은 `E0277`이고, 글자는 `.chars()`로 다루며 `len()`은 바이트 수다.
    5. `HashMap`은 `insert`·`get`(`Option<&V>`)·`entry().or_insert`를 쓰고, 순서가 정해져 있지 않으니 정렬해 출력한다.

!!! failure "가장 흔한 실수 3가지"
    - 범위 밖일 수 있는 위치를 `v[i]`로 읽어 패닉을 낸다.
    - 읽기 참조를 `push` 뒤에도 쓰거나 반복을 계속하는 `for x in &v` 안에서 `push`한다(`E0502`).
    - 해시맵 순회 순서에 기대어 출력이 매번 같다고 가정한다.

다음 강의: **08. 오류 처리와 `Result`**

## 더 읽기

- [The Rust Programming Language: 벡터](https://doc.rust-lang.org/book/ch08-01-vectors.html)
- [The Rust Programming Language: 문자열](https://doc.rust-lang.org/book/ch08-02-strings.html)
- [The Rust Programming Language: 해시맵](https://doc.rust-lang.org/book/ch08-03-hash-maps.html)
