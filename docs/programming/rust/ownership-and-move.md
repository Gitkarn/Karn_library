# 03. 소유권과 이동

!!! abstract "이 강의의 핵심 한 줄"
    값마다 소유자가 하나이고, 소유자가 스코프를 벗어나면 값은 버려진다. `String`처럼 힙의 데이터를 소유한 값을 대입하거나 함수에 넘기면 소유권이 이동해 원래 이름은 쓸 수 없고, 정수 같은 `Copy` 타입은 복사된다.

예상 소요 40분 · 선행 지식 00~02강 · 확인한 버전 Rust 1.100(에디션 2024)

## 이번 강의의 목표

- 소유권 규칙 세 가지를 말하고 값이 언제 버려지는지 예측한다.
- 이동과 복사(`Copy`)를 구분하고 `E0382` 오류의 원인을 찾는다.
- `clone`으로 복제하거나 소유권을 돌려받아 이동 문제를 푼다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```rust
let s1 = String::from("hi");
let s2 = s1;
println!("{s1}");
```

컴파일될까요, 아니면 어디가 문제일까요? 이론 2에서 확인하세요.

## 이론 1. 힙과 소유권 규칙

값은 크게 두 곳에 놓인다고 생각하면 됩니다. **스택**은 크기가 컴파일 때 정해진 값을 차곡차곡 쌓고 치우는 곳이고, **힙**은 실행 중에 크기가 정해지는 데이터를 위해 공간을 빌려 쓰는 곳입니다. 힙의 공간은 다 쓰면 돌려줘야 합니다. `i32`나 `bool`은 크기가 고정이라 값 자체가 변수에 들어갑니다. `String`(고쳐 쓸 수 있는 글자 묶음)은 글자들이 힙에 있고, 변수에는 그 글자를 가리키는 주소, 길이, 용량 세 값만 들어 있다고 보면 됩니다. `String::from("hello")`로 만듭니다.

힙 공간을 정리하는 책임을 정하는 규칙이 **소유권**입니다.

1. 모든 값에는 **소유자**가 있다(지금은 변수라고 생각해도 됩니다).
2. 한 시점에 소유자는 하나뿐이다.
3. 소유자가 **스코프**(`{ }`로 묶인 범위)를 벗어나면 값은 **버려진다**(`drop`). `String`이면 힙 공간이 이때 자동으로 정리된다.

정리하는 코드를 직접 쓸 필요가 없고, 규칙을 지켰는지는 컴파일러가 코드만 보고 검사합니다.

!!! warning "흔한 오해"
    소유권 오류는 실행해 봐야 알 수 있다고 생각하기 쉽습니다. 소유권 규칙은 컴파일할 때 검사되므로 어기면 프로그램이 만들어지지 않고, 지킨 프로그램은 이 검사 때문에 실행이 느려지지 않습니다.

## 이론 2. 이동과 Copy

**이동**은 값의 소유자가 바뀌어 원래 이름을 더 쓸 수 없게 되는 일입니다. `let s2 = s1;`에서 `String`은 `s1`이 가진 세 값(주소, 길이, 용량)이 `s2`로 옮겨지고 힙의 글자는 복사되지 않습니다. 둘 다 쓸 수 있다면 스코프가 끝날 때 같은 힙 공간을 두 번 정리하게 되므로 하나만 남깁니다. `Copy`가 아닌 값을 함수에 넘기는 것도 이동입니다.

```rust
--8<-- "examples/rust/ownership-and-move/use_after_move.rs"
```

```text
error[E0382]: borrow of moved value: `s1`
```

메시지 설명에는 `String`이 `Copy`를 구현하지 않는다는 말이 붙습니다. 값을 돌려받으려면 함수가 반환하게 해서 `let s = shout(s);`처럼 다시 받습니다.

그런데 정수는 달라서, `let m = n;` 뒤에도 `n`을 쓸 수 있습니다. 정수, 실수, `bool`, `char`, 그리고 이들로만 이뤄진 튜플은 `Copy` 타입이라 대입하거나 넘길 때 소유자가 바뀌지 않고 값이 **복사**됩니다. 버려질 때 정리가 필요한 `String` 같은 타입은 `Copy`가 될 수 없습니다. 그러니 `let b = a;`는 `a`의 타입이 `Copy`면 복사, 아니면 이동입니다.

!!! warning "흔한 오해"
    "대입하면 항상 이동한다"도, "대입하면 글자 데이터가 복사된다"도 틀립니다. `Copy`가 아닌 타입은 소유자가 바뀌어 원래 이름을 쓸 수 없고(`String`의 글자는 복사되지 않음), `Copy` 타입은 복사되어 원본이 남습니다.

## 이론 3. clone과 버려지는 시점

두 값을 모두 쓰고 싶으면 `clone()`으로 복제합니다. 어떻게 복제할지는 그 타입이 정하며, `String`은 힙의 글자까지 새로 복제해서 복제본을 고쳐도 원본은 그대로입니다. 데이터가 크면 복제 비용이 듭니다.

버려지는 시점은 이렇습니다. 소유자가 스코프를 벗어나면 **나중에 선언한 변수부터** 버려집니다. 값은 마지막으로 소유한 변수의 스코프 끝에서 버려집니다. 함수에 넘긴 값은 그 함수 안에 남아 있으면 함수가 끝날 때 버려지고, 돌려받았다면 받은 쪽의 스코프 끝에서 버려집니다(`give_back.rs`). `drop(x)`로 일찍 버릴 수도 있습니다. 시점을 눈으로 보려고 버려질 때 메시지를 찍는 `Noisy` 표식을 씁니다(`struct`와 `impl`은 이후 강의에서 배웁니다).

```rust
--8<-- "examples/rust/ownership-and-move/drop_order.rs"
```

```text
--8<-- "examples/rust/ownership-and-move/drop_order.expected"
```

`slot`은 다시 대입한 순간 앞의 값이 버려지고(`slot1 버려짐`), `second`는 `drop`으로 일찍 버려집니다. 나머지는 `main`이 끝날 때 선언의 역순입니다. `first`는 `moved`로 이동했으므로 `moved`의 자리에서 버려집니다.

!!! warning "흔한 오해"
    섀도잉(`let shadow = ...`을 다시 씀)이 앞의 값을 곧바로 버린다고 생각하기 쉽습니다. 이름만 가려질 뿐 `shadow1`은 스코프 끝까지 살아 있고 `shadow2`보다 나중에 버려집니다. 반대로 `slot = 새 값;`처럼 다시 대입하면 이전 값은 그 자리에서 버려집니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
rustc --edition 2024 --out-dir target examples/rust/ownership-and-move/demo.rs
./target/demo
```

```rust
--8<-- "examples/rust/ownership-and-move/demo.rs"
```

실행 결과입니다.

```text
--8<-- "examples/rust/ownership-and-move/demo.expected"
```

확인할 것: `n`은 `Copy`라 `m`에 대입한 뒤에도 쓸 수 있습니다. `s1.clone()`은 글자까지 복제하고 `let s3 = s1;`은 이동이라 이후 `s1`을 쓰면 `E0382`입니다. `take(a)`에서 `a`의 소유권이 함수로 넘어가고 돌려받지 않으므로 `a 버려짐`이 `take 호출 뒤`보다 먼저 나옵니다. 블록 안의 `c`는 `}`에서, `b`는 `main`이 끝날 때 버려집니다.

## 직접 해 보기

**소유권 주고받기**를 완성해 봅니다. 목표 출력은 `hello! / hello`입니다.

```rust
--8<-- "examples/rust/ownership-and-move/practice_starter.rs"
```

1. `shout`의 매개변수를 `mut text: String`으로 바꾸고 `text.push('!')`를 한 뒤 `text`를 돌려줍니다.
2. `main`에서 `shout(word)`를 부르기 전에 `word.clone()`을 `backup`에 보관합니다.
3. `loud`와 `backup`을 한 줄에 출력합니다.
4. 도전: `shout(word)` 뒤에 `println!("{word}")`를 쓰면 어떤 오류 코드가 나올지 예측합니다(실행하지 마세요).

??? success "예시 답안"
    ```rust
    --8<-- "examples/rust/ownership-and-move/practice_solution.rs"
    ```

    실행 결과입니다. 도전의 답은 `E0382`입니다. `word`의 소유권이 `shout`로 이동했기 때문입니다.

    ```text
    --8<-- "examples/rust/ownership-and-move/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 02강 복습: `if c { 1 } else { 2.5 }`처럼 `if`의 두 갈래 타입이 다르면 나오는 오류 코드는?"
    ??? success "정답과 해설"
        `E0308`(`mismatched types`)입니다. `if`가 값을 내려면 두 갈래의 타입이 같아야 합니다.

??? question "Q2. `let b = a;` 다음에 `a`를 쓰는 코드 중 컴파일되는 것은? (가) `a`가 정수 `5` (나) `a`가 `String`"
    ??? success "정답과 해설"
        **(가)**. 정수는 `Copy`라 복사되어 `a`가 남고, `String`은 이동해 `a`를 쓰면 `E0382`입니다.

??? question "Q3. `consume(s)`로 `String`을 넘긴 뒤에도 `s`를 쓰고 싶다면 방법 두 가지는?"
    ??? success "정답과 해설"
        `consume(s.clone())`처럼 복제본을 넘기거나, `consume`이 `String`을 반환하게 해 `let s = consume(s);`로 다시 받습니다.

??? question "Q4. 예시의 `take(a)`에서 `a 버려짐`이 `take 호출 뒤`보다 먼저 출력되는 이유는?"
    ??? success "정답과 해설"
        `a`의 소유권이 `take`로 이동했고 `take`가 돌려주지 않아 함수가 끝날 때 소유자 `item`과 함께 버려지기 때문입니다.

??? question "Q5. `let s2 = s1.clone();` 뒤에도 `s1`을 쓸 수 있는 이유는?"
    ??? success "정답과 해설"
        `String`의 `clone`이 글자까지 새로 복제해 `s2`가 그 복제본을 소유하므로, `s1`은 원래 값을 그대로 소유하기 때문입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 값의 소유자는 한 시점에 하나이고, 소유자가 스코프를 벗어나면 값이 버려진다.
    2. `String` 같은 값을 대입하거나 함수에 넘기면 소유권이 이동하고 원래 이름은 쓸 수 없다(`E0382`).
    3. 정수·실수·`bool`·`char` 등 `Copy` 타입은 이동 대신 복사된다.
    4. `clone()`은 타입이 정한 방식의 복제다. `String`은 글자까지 복제해 비용이 든다.
    5. 변수는 선언의 역순으로 버려지고, 다시 대입한 이전 값은 즉시, 섀도잉된 값은 스코프 끝에 버려진다.

!!! failure "가장 흔한 실수 3가지"
    - 값을 함수에 넘긴 뒤 그 변수를 다시 쓴다.
    - 타입을 보지 않고 대입은 항상 이동이라고(또는 항상 복사라고) 생각한다.
    - `E0382`가 날 때마다 `clone()`부터 붙여 불필요한 복제를 만든다.

다음 강의: **04. 참조와 빌림**

## 더 읽기

- [The Rust Programming Language: 소유권이란?](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)
- [Rust 레퍼런스: 소멸자](https://doc.rust-lang.org/reference/destructors.html)
