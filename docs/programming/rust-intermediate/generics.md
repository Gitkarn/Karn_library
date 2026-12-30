# 03. 제네릭

예상 소요 35분 · 선행 지식 [입문 05강 구조체와 메서드](../rust/structs-and-methods.md), [중급 02강 참조·라이프타임](references-and-lifetimes.md) · Rust 1.100.1(에디션 2024)

!!! abstract "이 강의의 핵심 한 줄"
    타입 매개변수로 구조와 동작을 한 번 정의하고, 각 구체 타입의 쌍에서 같은 메서드로 원본을 빌립니다.

## 이번 강의의 목표

- 제네릭 함수 시그니처에서 타입 매개변수의 선언과 사용을 구분한다.
- `Pair<T>`와 `impl<T> Pair<T>`를 작성하고 같은 메서드로 정수와 `String`을 빌린다.
- 호출 인자와 기대 타입이 추론에 주는 정보를 설명하고, 타입 정보가 부족한 호출을 고친다.

## 먼저 예측해 보기

02강에서는 `&str`을 받아 다시 `&str`을 반환했습니다. 이번에는 참조 대상의 타입을 `T`로 열어 둡니다. 다음 함수를 `&i32`와 `&String`으로 각각 호출하면 반환 타입은 무엇일까요?

```rust
--8<-- "examples/rust-intermediate/generics/demo.rs:function"
```

## 이론 1. 함수의 타입 매개변수

`borrow<T>`의 `<T>`는 함수가 쓸 타입 매개변수를 선언합니다. 입력 `&T`와 반환 `&T`는 같은 `T`를 가리킵니다. `&i32`를 넣으면 `T`는 `i32`, `&String`을 넣으면 `T`는 `String`입니다. 입력 참조가 하나이므로 반환 참조의 생략된 라이프타임도 입력 참조를 따릅니다.

!!! warning "흔한 오해"
    `T`는 호출마다 다른 타입이 될 수 있지만, 한 호출 안에 같은 이름으로 적힌 `T`에는 하나의 타입이 들어갑니다. 두 매개변수의 타입을 각각 정하려면 `T`와 `U`처럼 다른 이름을 선언합니다.

## 이론 2. 구조체와 메서드의 타입 매개변수

`Pair<T>`의 두 필드는 모두 `T`입니다. 예제는 `Pair<i32>`와 `Pair<String>`을 각각 만듭니다. 두 인스턴스는 서로 다른 구체 타입입니다. `impl<T> Pair<T>`에서 첫 번째 `<T>`는 구현 블록 안에서 쓸 이름을 선언하고, 두 번째 `<T>`는 그 이름을 구현 대상에 넣습니다. 생성자 `new`의 `Self`는 이 블록에서 `Pair<T>`를 뜻합니다.

`first(&self) -> &T`는 첫 필드의 공유 참조를 반환합니다. 02강의 메서드 생략 규칙에 따라 반환 참조는 `&self`에서 빌린 범위를 따릅니다. 두 인스턴스 모두 `first()`를 호출할 수 있으며, 반환 타입은 각각 `&i32`, `&String`입니다.

!!! warning "흔한 오해"
    정수 필드는 복사할 수 있어도 `first()`가 돌려주는 값은 필드의 참조입니다. `String`도 같은 메서드로 읽습니다. `new`에 넘긴 `String`은 쌍이 소유하고, `first()`를 호출한 뒤에도 쌍에 남아 있습니다.

## 이론 3. 타입을 추론할 단서

`Pair::new(12_i32, 8)`에서 첫 인자는 `T = i32`라는 단서를 줍니다. 두 번째 정수 리터럴도 같은 타입으로 결정됩니다. `Pair::new(String::from("pickup"), String::from("stock"))`에서는 두 인자로부터 `T = String`을 추론합니다. `let labels: Pair<String> = …`처럼 변수 타입을 적거나 `Pair::<String>::new(…)`처럼 경로에 타입을 명시할 수도 있습니다.

!!! warning "흔한 오해"
    `Vec::new()`에는 원소 타입을 알려 주는 인자가 없습니다. 이후 코드에 `push`처럼 원소 타입을 알려 주는 사용이 없으면 E0282가 납니다. 빈 벡터의 타입을 `Vec<String>`으로 명시하면 컴파일러가 필요한 단서를 얻습니다.

## 예시 따라가기

--8<-- "snippets/lesson/rust-run-intro.md"

```bash
mkdir -p target
rustc --edition 2024 -D warnings examples/rust-intermediate/generics/demo.rs --out-dir target
./target/demo
```

```rust
--8<-- "examples/rust-intermediate/generics/demo.rs"
```

```text
--8<-- "examples/rust-intermediate/generics/demo.expected"
```

`borrow`는 `first()`가 돌려준 참조를 그대로 넘깁니다. 이어서 양쪽 쌍의 두 번째 필드에 접근할 수 있는지 출력으로 확인합니다.

### 컴파일 실패 확인하기

각 실패 파일은 별도로 컴파일합니다. 첫 번째는 한 `T`에 `i32`와 `String`을 모두 대입하려 하고, 두 번째는 빈 벡터의 원소 타입을 결정할 정보가 부족합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/generics/mixed_pair.rs --out-dir target
rustc --edition 2024 -D warnings examples/rust-intermediate/generics/ambiguous_type.rs --out-dir target
```

```rust
--8<-- "examples/rust-intermediate/generics/mixed_pair.rs"
```

```text
error[E0308]: mismatched types
```

```rust
--8<-- "examples/rust-intermediate/generics/ambiguous_type.rs"
```

```text
error[E0282]: type annotations needed
```

복구 예제는 혼합 쌍을 만드는 함수에 타입 매개변수 두 개를 도입하고, 벡터에는 원소 타입을 직접 적습니다. 동일 타입 두 값을 넣는 본 예제의 `Pair<T>`는 그대로 사용합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/generics/recovered.rs --out-dir target
./target/recovered
```

```rust
--8<-- "examples/rust-intermediate/generics/recovered.rs"
```

```text
--8<-- "examples/rust-intermediate/generics/recovered.expected"
```

## 직접 해 보기

`examples/rust-intermediate/generics/practice_starter.rs`를 `target/practice.rs`로 복사해 작업합니다.

```rust
--8<-- "examples/rust-intermediate/generics/practice_starter.rs"
```

### 1단계 · 첫 필드 빌리기

`first` 메서드를 추가하고 첫 필드를 직접 출력하던 두 줄을 `first()` 호출로 바꿉니다. `number=12`와 `label=pickup`을 확인합니다.

??? success "1단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/generics/practice_solution.rs:first"
    ```

    메서드 이름은 필드와 같아도 됩니다. `quantities.first()`와 `labels.first()`는 각각 정수와 문자열을 빌립니다.

### 2단계 · 두 참조를 함께 반환하기

`both`를 추가합니다. 각 쌍에서 반환 튜플을 `let (_, other) = …` 형태로 분해해 두 번째 값만 골라 `other=8 / stock`을 출력합니다.

??? success "2단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/generics/practice_solution.rs:both"
    ```

    두 식 모두 필드 앞에 `&`가 있습니다. `(&T, &T)`의 두 참조는 같은 `self`에서 빌립니다.

### 3단계 · 라벨 쌍을 큐에 넣기

`Pair<String>`을 담는 빈 벡터를 타입 표기와 함께 만들고 `labels`를 옮깁니다. 큐의 첫 요소에서 `first()`를 호출해 `queued=pickup`을 출력합니다.

??? success "3단계 답안"
    ```rust
    --8<-- "examples/rust-intermediate/generics/practice_solution.rs:queue"
    ```

    `other_label`을 쓰는 마지막 출력이 끝났으므로 `labels`를 벡터에 옮길 수 있습니다. 이후에는 벡터의 요소에서 첫 라벨을 빌립니다.

편집한 파일은 `rustc --edition 2024 -D warnings target/practice.rs --out-dir target`으로 빌드하고 `./target/practice`를 실행합니다. 완성 답안의 전체 출력과 비교합니다.

```bash
rustc --edition 2024 -D warnings examples/rust-intermediate/generics/practice_solution.rs --out-dir target
./target/practice_solution
```

```text
--8<-- "examples/rust-intermediate/generics/practice_solution.expected"
```

## 확인 퀴즈

??? question "Q1. borrow에 &String을 넘기면 T와 반환 타입은 무엇인가요?"
    함수의 매개변수 타입 `&T`에서 `T`를 찾아 봅니다.

    ??? success "정답과 해설"
        `T`는 `String`이고 반환값은 `&String`입니다. 입력과 출력이 같은 타입 매개변수를 사용합니다.

??? question "Q2. Pair<T>의 한 값에 i32와 String을 넣을 수 있나요?"
    첫 필드와 둘째 필드에 적힌 타입을 비교합니다.

    ??? success "정답과 해설"
        이 구조체에서는 불가능합니다. 두 필드에 동일한 `T`가 적용됩니다. 각 타입을 따로 받으려면 `Pair<T, U>`처럼 두 매개변수를 선언합니다.

??? question "Q3. impl<T> Pair<T>의 첫 <T>는 무슨 역할인가요?"
    구조체 선언에 이미 같은 이름을 쓴 상태입니다.

    ??? success "정답과 해설"
        구현 블록의 타입 매개변수를 선언합니다. `struct Pair<T>`의 `T` 선언은 별도의 `impl`에 자동으로 들어오지 않습니다.

??? question "Q4. first()를 쓰고도 원래 String 쌍을 읽을 수 있나요?"
    `fn first(&self) -> &T`의 수신자와 반환 타입을 확인합니다.

    ??? success "정답과 해설"
        읽을 수 있습니다. 메서드는 쌍을 공유 빌림하고 필드의 참조를 반환하므로 `String`은 쌍이 계속 소유합니다.

??? question "Q5. Vec::new()의 원소 타입을 어디에 표시할 수 있나요?"
    빈 벡터를 `Pair<String>` 용으로 만들고 아직 요소를 넣지 않습니다.

    ??? success "정답과 해설"
        `let queue: Vec<Pair<String>> = Vec::new();`처럼 변수의 타입을 적거나 `Vec::<Pair<String>>::new()`처럼 경로에 적습니다.

## 한 장 요약

- `fn borrow<T>(value: &T) -> &T`는 인자에서 빌린 타입을 반환에도 사용합니다.
- `impl<T> Pair<T>`로 여러 구체 타입의 쌍에 같은 메서드를 제공합니다.
- 인자나 사용 문맥이 타입을 정하기에 부족하면 타입을 명시할 수 있습니다.
- [04강 Trait·다형성](traits-and-polymorphism.md)에서 제네릭 함수가 호출할 수 있는 공통 동작을 정의합니다.

## 더 읽기

- [The Rust Programming Language · 제네릭 데이터 타입](https://doc.rust-lang.org/book/ch10-01-syntax.html)
- [Rust 오류 코드 E0282 · 타입 정보가 부족한 경우](https://doc.rust-lang.org/error_codes/E0282.html)
