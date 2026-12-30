---
title: Rust 개요
---

# Rust 입문

프로그래밍이 처음이거나 다른 언어를 몰라도 읽을 수 있는 독립 과정입니다. 각 강의는 **이론 → 예시 → 직접 해 보기 → 퀴즈 → 한 장 요약** 순서이고, 강의에 포함된 예제 파일은 CI가 컴파일해 실행하고, 출력이 정해진 예제는 출력까지 검사합니다(직접 해 보기 뼈대는 컴파일과 종료 상태만 보고, 의도한 컴파일 실패·패닉 예제는 오류 코드와 문구를 검사합니다). 일반 교과서 수준의 공개 지식만 다루며, 준비물은 Rust 설치(00강)뿐입니다. 코드는 에디션 2024 기준이라 Rust 1.85 이상이 필요합니다.

## 학습 경로

설치와 실행 → 값과 변수 → 함수와 흐름 → 소유권 → 참조 → 구조체 → 열거형 → 컬렉션 → 오류 처리 → 모듈과 테스트. 이 과정의 핵심은 03~04강의 소유권과 빌림이고, 앞의 세 강의가 그 준비이며 05~07강은 그 규칙을 구조체·열거형·컬렉션에 적용합니다. 08~09강은 실패를 값으로 다루는 법과 코드를 나누고 시험하는 법으로 입문을 마무리합니다. 앞 강의의 개념을 뒤 강의가 다시 쓰므로 순서대로 읽는 것을 권합니다. 컴파일러가 일부러 오류를 내는 예제도 있어서, 그 경우 본문에 오류 코드(`E0382` 등)와 핵심 문구를 보여 줍니다.

| 강의 | 주제 | 상태 |
|---|---|---|
| [00. 설치와 cargo 첫 실행](install-and-cargo.md) | rustup, cargo new·run·build, 출력 읽기 | 공개 |
| [01. 값, 변수, 타입](variables-and-types.md) | `let`과 `mut`, 섀도잉, 스칼라 타입, 정수 오버플로 | 공개 |
| [02. 함수와 제어 흐름](functions-and-control-flow.md) | 식과 문, `if`, `loop`, `while`, `for` | 공개 |
| [03. 소유권과 이동](ownership-and-move.md) | 이동, `Copy`, `clone`, 버려지는 시점 | 공개 |
| [04. 참조와 빌림](references-and-borrowing.md) | `&`와 `&mut`, 슬라이스, `&str` | 공개 |
| [05. 구조체와 메서드](structs-and-methods.md) | `struct`, `impl`, `&self`·`&mut self`·`self` | 공개 |
| [06. 열거형과 `match`](enums-and-match.md) | `enum`, `match`, `Option`, `if let` | 공개 |
| [07. 컬렉션과 문자열](collections-and-strings.md) | `Vec`, `String`, `HashMap` | 공개 |
| [08. 오류 처리와 `Result`](error-handling-with-result.md) | `panic!`과 `Result`, `unwrap`·`expect`, `?` | 공개 |
| [09. 모듈, 패키지, `cargo test`](modules-packages-and-tests.md) | `mod`, `pub`, `use`, 크레이트와 패키지, `#[test]` | 공개 |

이 표의 00~09강이 입문 과정의 전부입니다.

## 입문 다음 단계

입문을 마치면 [중급 준비 실습](../rust-intermediate/preparation.md)에서 아래 내용을 하나의 작은 라이브러리로 복습합니다.

1. [03강 소유권과 이동](ownership-and-move.md)과 [04강 참조와 빌림](references-and-borrowing.md)을 복습하고, 값을 읽기만 하는 함수에 참조를 전달합니다.
2. [08강 오류 처리](error-handling-with-result.md)처럼 실패할 수 있는 입력 변환을 `Result`로 반환합니다.
3. [09강 모듈과 테스트](modules-packages-and-tests.md)처럼 변환 함수를 모듈로 분리하고 성공·실패 사례를 `cargo test`로 검사합니다.

이어서 [중급 01강 소유권·이동 심화](../rust-intermediate/ownership-and-partial-moves.md)와 [02강 참조·라이프타임](../rust-intermediate/references-and-lifetimes.md)을 읽습니다. 후속 주제는 [Rust 중급 개요](../rust-intermediate/index.md)에 있습니다.

강의를 쓰는 규칙은 [강의 템플릿](../../meta/lesson-template.md)에 있습니다.
