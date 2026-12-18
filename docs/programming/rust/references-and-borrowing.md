# 04. 참조와 빌림

!!! abstract "이 강의의 핵심 한 줄"
    참조(`&`, `&mut`)는 소유권을 가져가지 않고 값을 빌려 쓴다. 겹치는 구간에서 읽기 참조는 여러 개 가능하고 변경 참조는 하나뿐이며 둘은 함께 쓸 수 없고, 참조는 가리키는 값보다 오래 살 수 없다. 슬라이스(`&str`, `&[T]`)는 연속된 일부를 빌린다.

예상 소요 40분 · 선행 지식 00~03강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- `&`와 `&mut`로 값을 빌려 넘기고 `*`로 가리키는 값을 고친다.
- 빌림 규칙과 `E0502`·`E0499`·`E0597` 오류의 원인을 설명한다.
- 슬라이스와 `&str`을 만들고 문자열 위치가 바이트라는 것을 설명한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
let mut s = String::from("hi");
let r = &s;
s.push('!');
println!("{r}");
```

컴파일될까요? 이론 2에서 확인하세요.

## 이론 1. 참조와 빌림

03강처럼 값을 넘기면 소유권이 이동합니다. 소유권을 넘기지 않고 쓰게 하려면 **참조**를 넘깁니다. `&text`는 `text`를 가리키는 **읽기 참조**이고, 이렇게 값을 빌려 쓰는 일을 **빌림**이라 합니다. 함수는 `fn length_of(s: &String)`처럼 참조를 받습니다. 빌린 쪽은 값의 소유자가 아니므로 함수가 끝나도 값이 버려지지 않고, 호출한 쪽은 이후에도 `text`를 쓸 수 있습니다.

`&`로 빌린 값은 (지금까지 배운 타입은) 읽기만 됩니다. 고치려면 `&mut` 참조가 필요합니다. 소유한 지역 변수에서 `&mut`를 만들려면 `let mut`로 선언해야 하고, 이미 얻은 `&mut` 참조는 `mut` 없이 받아도 고칠 수 있습니다. 호출은 `add_bang(&mut text)`, 매개변수는 `s: &mut String`입니다. 읽기 참조로 고치려 하면 컴파일되지 않습니다.

```rust
--8<-- "examples/rust/references-and-borrowing/mutate_through_shared_ref.rs"
```

```text
error[E0596]: cannot borrow `*s` as mutable, as it is behind a `&` reference
```

참조가 가리키는 값에 직접 접근하려면 `*`를 씁니다. `&mut i32`를 받은 함수에서 `*n += 1`은 가리키는 정수를 1 늘립니다. `s.push('!')`처럼 메서드를 부를 때는 `*`를 생략해도 됩니다.

!!! warning "흔한 오해"
    `&text`를 넘기면 `text`가 이동해 못 쓰게 된다고 생각하기 쉽지만, 참조를 넘기는 것은 빌림이라 호출 뒤에도 `text`를 쓸 수 있습니다. 또 지금까지 배운 타입은 `&`로 받으면 고칠 수 없습니다.

## 이론 2. 빌림 규칙

빌림에는 규칙이 있습니다. 한 값에 대해 **읽기 참조는 여러 개**가 동시에 있을 수 있고, **변경 참조는 하나**만 있을 수 있으며, 읽기와 변경은 **겹칠 수 없습니다**. 읽는 중 내용이 바뀌거나 두 곳에서 동시에 고치는 일을 막기 위해서입니다. 예측 문제는 `r`을 나중에 쓰는데 그 전에 `s.push`로 고치려 해서 `E0502`입니다.

```rust
--8<-- "examples/rust/references-and-borrowing/mutate_while_borrowed.rs"
```

```text
error[E0502]: cannot borrow `s` as mutable because it is also borrowed as immutable
```

`&mut s`를 두 번 만들고 둘 다 쓰면 `E0499`입니다(`two_mutable_borrows.rs`). 또 하나는 참조가 **가리키는 값보다 오래 살 수 없다**는 규칙입니다. 값이 먼저 버려지면 참조가 사라진 값을 가리키기 때문입니다.

```rust
--8<-- "examples/rust/references-and-borrowing/dangling_reference.rs"
```

```text
error[E0597]: `x` does not live long enough
```

"겹침"은 참조가 만들어진 뒤 **마지막으로 쓰이는 곳까지**를 말합니다. 스코프 끝까지가 아닙니다. 그래서 `r1`, `r2`를 마지막으로 쓴 다음 줄에서는 `&mut`를 만들 수 있습니다.

!!! warning "흔한 오해"
    같은 스코프(`{ }`)에 `&`와 `&mut`가 함께 있으면 안 된다고 생각하기 쉽습니다. 기준은 스코프가 아니라 사용 구간의 겹침이라, 읽기 참조를 마지막으로 쓴 뒤라면 `&mut`를 만들어도 됩니다.

## 이론 3. 슬라이스와 &str

**슬라이스**는 연속된 일부를 빌린 참조입니다. `&s[1..4]`는 1번부터 3번까지이고, 범위의 끝을 포함하지 않는 규칙은 02강과 같습니다. 글자 조각은 `&str`, 배열(`[10, 20, 30]`처럼 같은 타입 값의 고정 길이 묶음)의 조각은 `&[i32]`입니다. 소스에 쓴 `"hello"`도 프로그램에 들어 있는 글자를 가리키는 `&str`입니다. `String`은 글자를 소유하고 `&str`은 빌린 조각입니다.

함수의 매개변수를 `&str`로 받으면 `String`의 참조(`&text`)나 문자열 리터럴을 받습니다(소유된 `String`을 넘기면 `E0308`). 슬라이스도 빌림이라 마지막으로 읽기 전에는 원본을 바꿀 수 없습니다.

```rust
--8<-- "examples/rust/references-and-borrowing/clear_while_slice_alive.rs"
```

`word`가 `s`를 빌렸는데 `s.clear()` 뒤에 `word`를 읽으므로 `E0502`입니다.

`String`과 `&str`은 UTF-8이고 위치는 글자 수가 아니라 **바이트** 단위입니다. 완성형 한글은 3바이트라서 `"안녕 하세요".len()`은 `6`이 아니라 `16`이고, 글자의 중간에서 자르면 실행 중 패닉합니다.

```rust
--8<-- "examples/rust/references-and-borrowing/char_boundary_panic.rs"
```

```text
byte index 1 is not a char boundary
```

!!! warning "흔한 오해"
    `len()`이 글자 수라고 생각하기 쉽습니다. `len()`은 바이트 수이고 `chars().count()`는 스칼라 값 수(결합 문자는 따로)입니다. 영문자만 있으면 같아 보입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/references-and-borrowing/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/references-and-borrowing/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/references-and-borrowing/demo.expected"
```

확인할 것: `length_of(&text)`는 빌리기만 하고 `add_bang(&mut text)`는 원본을 고칩니다. 읽기 참조 `r1`, `r2`를 마지막으로 쓴 뒤에 `&mut text`를 만듭니다. `bump`의 `*n += 1`로 `9`가 `10`이 되고, `&numbers[1..4]`는 `20, 30, 40`입니다.

## 직접 해 보기

**첫 단어 길이와 초기화**를 완성해 봅니다. 목표 출력은 `첫 단어 길이: 6`과 `score = 0`입니다. 맨 위의 `#![allow(unused)]`는 쓰지 않은 값의 경고를 끄는 줄입니다.

```rust
--8<-- "examples/rust/references-and-borrowing/practice_starter.rs"
```

1. `s.find(' ')`로 첫 공백 위치를 찾아 있으면 그 값을, 없으면 `s.len()`을 돌려줍니다.
2. `reset_to_zero`에서 `*n = 0;`으로 가리키는 값을 0으로 바꿉니다.
3. 도전: 첫 단어의 길이(숫자)를 담고 `clear()` 뒤에 쓰면 오류일까요? `&str` 조각을 담아 `clear()` 뒤에 읽으면요? 앞에서 마지막으로 읽으면요?

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/references-and-borrowing/practice_solution.rs"
    ```

    실행 결과입니다. 숫자는 값이라 오류가 없습니다. `&str` 조각은 `clear()` 뒤에 읽으면 `E0502`, 앞에서 마지막으로 읽으면 컴파일됩니다.

    ```text
    --8<-- "examples/rust/references-and-borrowing/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 03강 복습: `let s2 = s1;` 뒤에 `s1`(`String`)을 쓰면 나오는 오류 코드는?"
    ??? success "정답과 해설"
        `E0382`(`borrow of moved value`)입니다. `String`은 `Copy`가 아니라 이동합니다.

??? question "Q2. `let mut s`의 `String`에서 `let r = &s;` 다음에 `r`을 출력하고 `s.push('!');`를 하면 컴파일될까요?"
    ??? success "정답과 해설"
        컴파일됩니다. `r`을 마지막으로 쓴 뒤에는 사용 구간이 끝나 `push`가 겹치지 않습니다. 순서를 바꾸면 `E0502`이고, `s`가 `let mut`가 아니면 `E0596`입니다.

??? question "Q3. `let a = [10, 20, 30, 40, 50];`일 때 `&a[1..3]`에 든 값과 길이는?"
    A) `[10, 20]`, 2  B) `[20, 30]`, 2  C) `[20, 30, 40]`, 3  D) `[10, 20, 30]`, 3

    ??? success "정답과 해설"
        **B**. 1번부터 시작해 끝(3번)은 포함하지 않으므로 `20, 30`이고 길이는 2입니다.

??? question "Q4. 글자 조각 `안녕 하세요`(`&str`)의 `len()` 값은?"
    A) 6  B) 16  C) 10  D) 컴파일 오류

    ??? success "정답과 해설"
        **B**. `len()`은 바이트 수입니다. 완성형 음절 5개가 15바이트이고 공백이 1바이트입니다. `chars().count()`는 6입니다.

??? question "Q5. 함수의 매개변수를 `&String` 대신 `&str`로 받으면 좋은 점은?"
    ??? success "정답과 해설"
        `String`의 참조(`&text`)와 문자열 리터럴을 모두 넘길 수 있습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `&값`은 읽기 참조, `&mut 값`은 변경 참조이며 둘 다 소유권을 가져가지 않는다.
    2. 읽기 참조는 여러 개, 변경 참조는 하나이고 둘은 겹쳐 쓸 수 없다. 위반하면 `E0502`·`E0499`다.
    3. 겹침은 스코프가 아니라 참조의 마지막 사용까지의 구간으로 판단한다.
    4. 참조는 가리키는 값보다 오래 살 수 없다(`E0597`).
    5. 슬라이스(`&s[a..b]`)는 끝을 포함하지 않는 일부를 빌리고, 문자열 위치는 글자 수가 아닌 바이트다.

!!! failure "가장 흔한 실수 3가지"
    - 읽기 참조를 나중에 쓰면서 그 전에 원본을 고친다(`E0502`).
    - `&`로 받은 값을 고치려 한다(`E0596`).
    - `len()`을 글자 수로 보고 글자 중간을 잘라 패닉을 낸다.

다음 강의: **05. 구조체와 메서드**

## 더 읽기

- [The Rust Programming Language: 참조와 빌림](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)
- [The Rust Programming Language: 슬라이스 타입](https://doc.rust-lang.org/book/ch04-03-slices.html)
