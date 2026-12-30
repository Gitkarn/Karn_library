---
title: C++ 입문 개요
---

# C++ 입문

프로그래밍이 처음이거나 현대 C++(C++20)를 처음 배우는 독자를 위한 독립 입문 과정입니다. 각 강의는 **이론 → 예시 → 직접 해 보기 → 퀴즈 → 한 장 요약** 순서로 구성되며, 강의에 포함된 C++20 예제 코드는 CI가 `-Wall -Wextra -Werror` 및 AddressSanitizer·UBSan과 함께 직접 컴파일·실행해 출력을 검증합니다. 일반 교과서 수준의 공개 지식만 다루며, 준비물은 C++20을 지원하는 컴파일러(`g++` 또는 `clang++`, 00강 안내)뿐입니다.

## 학습 경로

컴파일러 설치와 첫 실행 → 변수·`auto`·문자열과 입출력 → 조건문과 반복문 → 함수와 참조 기초 → `std::vector`와 표준 컨테이너 → 클래스와 객체 기초 → 표준 알고리즘과 람다 맛보기 → 파일 입출력·예외·스마트 포인터 맛보기. 처음부터 경고 옵션(`-Wall -Wextra -std=c++20`)을 켜고 `std::string`·`std::vector` 같은 표준 라이브러리 도구로 안전하게 입문합니다.

| 강의 | 주제 | 난이도 | 선수 지식 |
|---|---|---|---|
| [00. 컴파일러 설치와 첫 실행](install-and-first-run.md) | `g++`/`clang++`, `-Wall -Wextra -std=c++20`, `std::cout`, 오류 메시지 읽기 | 입문 | 선수 지식 없음. 00강에서 소스 파일 저장과 터미널 실행부터 안내한다. |
| [01. 변수, auto, 문자열과 입출력](variables-and-io.md) | `int`·`double`·`std::string`, `auto`, `std::cin`/`std::getline` 기초와 흔한 실수 | 입문 | 입문 00강의 C++20 소스 컴파일과 실행, 경고와 출력 구분. |
| [02. 조건문과 반복문](conditionals-and-loops.md) | `if`/`else`, `switch`, `for`·범위 기반 `for`·`while`, `break`/`continue` | 입문 | 입문 01강의 변수, 비교에 쓰는 값, `std::cout`으로 결과 확인하기. |
| [03. 함수와 참조 기초](functions-and-references.md) | 값 전달, `const` 참조(`const T&`), 기본 인자, 함수 오버로딩 맛보기 | 기초 | 입문 01강의 변수와 `const`, 02강의 분기와 결과를 출력하는 반복문. |
| [04. `std::vector`와 표준 컨테이너 첫걸음](vectors-and-containers.md) | `std::vector`·`std::array`·`std::map` 기초, `[]` vs `.at()` 경계 검사, `push_back`·`size` | 기초 | 입문 02강의 반복과 조건 검사, 03강의 참조 매개변수와 값 전달. |
| [05. 클래스와 객체 기초](classes-and-objects.md) | `struct`/`class` 기본 접근 제어, 생성자·멤버 초기화 리스트, `const` 멤버 함수, 캡슐화 | 기초 | 입문 01강의 값 초기화, 03강의 함수와 `const` 참조, 04강의 표준 타입 사용. |
| [06. 표준 알고리즘과 람다 맛보기](algorithms-and-lambdas.md) | `std::sort`·`std::find`·`std::count_if`, 람다 캡처(`[=]`/`[&]`) 기초와 수명 주의 | 기초 | 입문 02강의 비교식, 03강의 함수 호출, 04강의 벡터 순회와 `begin()`/`end()`. |
| [07. 파일 입출력, 예외, 스마트 포인터 맛보기](files-exceptions-and-smart-pointers.md) | `std::ofstream`/`std::ifstream`, `try`/`catch(const std::exception&)`, `std::unique_ptr`, 심화 연결 | 기초 | 입문 03강의 `const` 참조, 04강의 표준 라이브러리 사용, 05강의 스코프 안 객체. |

## 기존 C++ 심화 시리즈와의 연결

1단계 입문(00~07강)을 마쳤거나 C++ 기초 문법과 표준 컨테이너에 익숙하다면 [2단계 01. 타입과 초기화](../cpp/types-and-initialization.md)부터 읽습니다. 객체 관리와 동시성까지 이어지는 전체 순서는 [C++ 학습 순서](../cpp/index.md)에서 확인할 수 있습니다.

강의를 쓰는 규칙은 [강의 템플릿](../../meta/lesson-template.md)에 있습니다.
