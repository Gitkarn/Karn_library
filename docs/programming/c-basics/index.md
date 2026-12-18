---
title: C 입문 개요
---

# C 입문

프로그래밍이 처음이거나 C를 처음 배우는 독자를 위한 독립 입문 과정입니다. 각 강의는 **이론 → 예시 → 직접 해 보기 → 퀴즈 → 한 장 요약** 순서로 구성되며, 강의에 포함된 C17 예제 코드는 CI가 `-Wall -Wextra -Werror` 및 AddressSanitizer·UBSan과 함께 직접 컴파일·실행해 출력을 검증합니다. 일반 교과서 수준의 공개 지식만 다루며, 준비물은 C 컴파일러(`gcc` 또는 `clang`, 00강 안내)뿐입니다.

## 학습 경로

컴파일러 설치와 첫 실행 → 변수와 입출력 → 조건문과 반복문 → 함수와 프로그램 나누기 → 배열과 문자열 → 포인터 기초 → 구조체와 파일 입출력 → 디버깅과 동적 메모리 맛보기. C는 컴파일 단계에서 타입을 확인하지만 메모리와 입출력 오류는 개발자가 직접 챙겨야 하므로, 처음부터 경고 옵션(`-Wall -Wextra -std=c17`)을 켜고 작은 예제를 직접 컴파일·실행하며 익힙니다.

| 강의 | 주제 | 상태 |
|---|---|---|
| [00. 컴파일러 설치와 첫 실행](install-and-first-run.md) | `gcc`/`clang`, `-Wall -Wextra -std=c17`, 오류 메시지 읽기 | 공개 |
| [01. 변수, 기본 자료형, 입출력](variables-and-io.md) | `int`·`double`·`char`, `printf`/`scanf` 기초와 흔한 실수 | 공개 |
| [02. 조건문과 반복문](conditionals-and-loops.md) | `if`/`else`, `switch`와 fall-through, `for`·`while`·`do-while`, `break`/`continue` | 공개 |
| [03. 함수와 프로그램 나누기](functions-and-headers.md) | 값 전달, 반환값, 함수 선언·정의, 헤더와 소스 파일 분리 기초 | 공개 |
| [04. 배열과 문자열 기초](arrays-and-strings.md) | 고정 크기 배열, 경계 밖 접근 UB, 널 종료 문자열(`\0`), `strlen`/`strcmp`/`snprintf` | 공개 |
| [05. 포인터 첫걸음](pointers-basics.md) | 주소(`&`)와 역참조(`*`), `NULL` 검사, 함수 주소 전달, 배열과 포인터 구분 | 공개 |
| [06. 구조체와 파일 입출력](structs-and-files.md) | `struct`·`.`/`->`, `fopen`/`fprintf`/`fgets`/`fclose`, 입출력 오류 검사 | 공개 |
| [07. 디버깅과 동적 메모리 맛보기](debugging-and-malloc.md) | `malloc`/`free`, `NULL` 검사, ASan/UBSan으로 메모리 버그 잡기, 심화 연결 | 공개 |

## 기존 C 심화 시리즈와의 연결

이 과정(00~07강)을 마친 뒤 메모리 배치, 동적 할당, 정의되지 않은 동작(UB), 캐시와 성능 측정 등 시스템 수준의 주제를 더 깊이 공부하고 싶다면 [C (심화) 시리즈](../c/index.md)로 이어서 학습할 수 있습니다. 이미 C 기초 문법과 포인터에 익숙한 독자는 바로 심화 시리즈부터 읽어도 됩니다.

강의를 쓰는 규칙은 [강의 템플릿](../../meta/lesson-template.md)에 있습니다.
