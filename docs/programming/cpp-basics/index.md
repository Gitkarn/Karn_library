---
title: C++ 입문 개요
---

# C++ 입문

프로그래밍이 처음이거나 현대 C++(C++20)를 처음 배우는 독자를 위한 독립 입문 과정입니다. 각 강의는 **이론 → 예시 → 직접 해 보기 → 퀴즈 → 한 장 요약** 순서로 구성되며, 강의에 포함된 C++20 예제 코드는 CI가 `-Wall -Wextra -Werror` 및 AddressSanitizer·UBSan과 함께 직접 컴파일·실행해 출력을 검증합니다. 일반 교과서 수준의 공개 지식만 다루며, 준비물은 C++20을 지원하는 컴파일러(`g++` 또는 `clang++`, 00강 안내)뿐입니다.

## 학습 경로

컴파일러 설치와 첫 실행 → 변수·`auto`·문자열과 입출력 → 조건문과 반복문 → 함수와 참조 기초 → `std::vector`와 표준 컨테이너 → 클래스와 객체 기초 → 표준 알고리즘과 람다 맛보기 → 파일 입출력·예외·스마트 포인터 맛보기. 처음부터 경고 옵션(`-Wall -Wextra -std=c++20`)을 켜고 `std::string`·`std::vector` 같은 표준 라이브러리 도구로 안전하게 입문합니다.

| 강의 | 주제 | 상태 |
|---|---|---|
| [00. 컴파일러 설치와 첫 실행](install-and-first-run.md) | `g++`/`clang++`, `-Wall -Wextra -std=c++20`, `std::cout`, 오류 메시지 읽기 | 공개 |
| [01. 변수, auto, 문자열과 입출력](variables-and-io.md) | `int`·`double`·`std::string`, `auto`, `std::cin`/`std::getline` 기초와 흔한 실수 | 공개 |
| [02. 조건문과 반복문](conditionals-and-loops.md) | `if`/`else`, `switch`, `for`·범위 기반 `for`·`while`, `break`/`continue` | 공개 |
| [03. 함수와 참조 기초](functions-and-references.md) | 값 전달, `const` 참조(`const T&`), 기본 인자, 함수 오버로딩 맛보기 | 공개 |
| [04. `std::vector`와 표준 컨테이너 첫걸음](vectors-and-containers.md) | `std::vector`·`std::array`·`std::map` 기초, `[]` vs `.at()` 경계 검사, `push_back`·`size` | 공개 |
| [05. 클래스와 객체 기초](classes-and-objects.md) | `struct`/`class` 기본 접근 제어, 생성자·멤버 초기화 리스트, `const` 멤버 함수, 캡슐화 | 공개 |
| [06. 표준 알고리즘과 람다 맛보기](algorithms-and-lambdas.md) | `std::sort`·`std::find`·`std::count_if`, 람다 캡처(`[=]`/`[&]`) 기초와 수명 주의 | 공개 |
| [07. 파일 입출력, 예외, 스마트 포인터 맛보기](files-exceptions-and-smart-pointers.md) | `std::ofstream`/`std::ifstream`, `try`/`catch(const std::exception&)`, `std::unique_ptr`, 심화 연결 | 공개 |

## 기존 C++ 심화 시리즈와의 연결

이 과정(00~07강)을 마친 뒤 객체 수명, RAII, 복사·이동 시맨틱, 템플릿, Concepts, Ranges, 동시성과 메모리 모델 등 C++ 언어의 깊은 주제를 공부하고 싶다면 [C++ (심화) 시리즈](../cpp/index.md)로 이어서 학습할 수 있습니다. 이미 C++ 기본 문법과 표준 컨테이너에 익숙한 독자는 바로 심화 시리즈부터 읽어도 됩니다.

강의를 쓰는 규칙은 [강의 템플릿](../../meta/lesson-template.md)에 있습니다.
