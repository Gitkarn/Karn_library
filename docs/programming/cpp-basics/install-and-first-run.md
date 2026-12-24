# 00. 컴파일러 설치와 첫 실행

!!! abstract "이 강의의 핵심 한 줄"
    C++ 소스 파일(`.cpp`)은 `g++` 또는 `clang++`로 실행 파일로 번역한 뒤 실행한다. 처음부터 `-Wall -Wextra -std=c++20` 옵션을 켜 두면 실수를 실행 전에 빠르게 잡을 수 있다.

예상 소요 30분 · 선행 지식 없음(터미널을 처음 써도 됩니다) · 확인한 버전 C++20 (GCC 15.2 / Clang)

## 이번 강의의 목표

- 터미널에서 `g++ --version` 또는 `clang++ --version`으로 C++ 컴파일러 설치를 확인한다.
- `-Wall -Wextra -std=c++20` 옵션을 붙여 `std::cout` 프로그램을 컴파일하고 실행한다.
- 컴파일러의 오류(`error`)와 경고(`warning`) 메시지에서 파일, 줄 번호, 원인을 찾아 고친다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```cpp
#include <iostream>

int main() {
    std::cout << "Hello, C++20!\n";
    return 0;
}
```

이 코드를 실행하면 화면에 무엇이 나올까요? `std::cout <<`과 `\n`은 각각 어떤 역할을 할까요? 아래 이론과 예시에서 확인해 보세요.

## 이론 1. C++ 컴파일러와 빌드·실행 흐름

사람이 작성한 C++ **소스 코드**(`.cpp` 파일)는 컴퓨터가 바로 실행하지 못합니다. **컴파일러**가 소스 코드를 기계어로 번역하고 C++ 표준 라이브러리와 연결(링킹)해 **실행 파일**을 만든 뒤, 그 실행 파일을 터미널에서 실행합니다.

대표적인 C++ 컴파일러는 다음과 같습니다.

| 컴파일러 | 특징 |
|---|---|
| `g++` | GNU Compiler Collection의 C++ 프런트엔드. Linux와 Windows(MSYS2/MinGW)에서 널리 쓰인다 |
| `clang++` | LLVM 기반 C++ 컴파일러. macOS(Xcode Command Line Tools)와 Linux에서 널리 쓰인다 |

Linux와 macOS에서는 보통 `c++` 명령이 시스템 기본 C++ 컴파일러(`g++` 또는 `clang++`)를 가리킵니다. 다만 운영체제나 설치 구성에 따라 `c++` 명령이 없을 수도 있으므로, 설치 후 버전을 직접 확인해야 합니다.

!!! warning "흔한 오해"
    `.cpp` 파일을 수정하고 저장만 하면 프로그램 동작이 바뀐다고 생각하기 쉽습니다. C++에서는 코드를 고칠 때마다 **다시 컴파일**해야 새 실행 파일에 변경이 반영됩니다.

## 이론 2. 설치 확인과 C++20 필수 옵션

운영체제별 공식 설치 경로를 따르세요. Ubuntu/Debian은 `g++`(또는 `build-essential`), macOS는 `xcode-select --install`, Windows는 MSYS2(MinGW-w64)나 Visual Studio Build Tools를 사용합니다. 설치 후 새 터미널에서 버전을 확인합니다.

```bash
g++ --version
# 또는 macOS/Clang 환경이라면
clang++ --version
```

버전이 출력되면 준비가 끝납니다. C++20 코드를 컴파일할 때는 다음 옵션을 기본으로 붙입니다.

- `-std=c++20`: ISO C++20 표준 규칙으로 컴파일합니다. 컴파일러 버전에 따라 기본 표준이 다를 수 있으므로 명시해야 환경 차이를 줄일 수 있습니다.
- `-Wall -Wextra`: 문법 오류는 아니지만 버그 가능성이 큰 코드(초기화하지 않은 변수, 쓰지 않는 변수, 부호 비교 등)에 경고(`warning`)를 띄워 줍니다.
- `-o 이름`: 생성할 실행 파일의 경로와 이름을 정합니다. 생략하면 유닉스 계열에서는 보통 `a.out`, Windows(MinGW 등)에서는 `a.exe`가 생깁니다.

```bash
g++ -Wall -Wextra -std=c++20 hello.cpp -o hello
./hello
```

Windows PowerShell이나 명령 프롬프트에서는 `./hello` 대신 `.\hello.exe`로 실행합니다.

!!! warning "흔한 오해"
    `-Wall` 옵션 하나면 모든 경고가 빠짐없이 켜진다고 오해하기 쉽습니다. `-Wall`은 자주 유용한 기본 경고 묶음만 켜므로, `-Wextra`를 함께 써야 더 많은 잠재적 실수를 잡을 수 있습니다.

## 이론 3. `std::cout` 출력과 컴파일러 메시지 읽기

`<iostream>`의 `std::cout`과 삽입 연산자 `<<`로 값을 출력합니다. 여러 값을 `std::cout << "합: " << (3 + 4) << '\n';`처럼 이어 보낼 수 있습니다. 줄바꿈은 보통 `'\n'`을 씁니다(`std::endl`은 출력 버퍼를 매번 비워 반복문에서 느려질 수 있음).

컴파일러 진단은 대부분 **`파일이름:줄번호:칸번호: 종류: 설명`** 형식으로 나옵니다. 세미콜론(`;`)을 빠뜨렸을 때의 예입니다.

```text
hello.cpp:5:5: error: expected ';' before 'return'
    4 |     std::cout << "Hello, C++20!\n"
      |                                   ^
      |                                   ;
    5 |     return 0;
      |     ~~~~~~
```

- `error:`는 컴파일 실패를 뜻하며 실행 파일이 생성되지 않습니다. 위 예에서는 5번 줄 `return` 앞에 `;`가 빠졌다고 알려 줍니다(실제 누락 위치는 4번 줄 끝입니다).
- `warning:`은 실행 파일이 만들어지더라도 의도와 다르게 동작할 위험이 크다는 신호입니다. 입문 단계에서는 경고도 모두 고치는 습관을 들입니다.
- 오류가 여러 줄 쏟아지면 **맨 첫 번째 오류**부터 고치고 다시 컴파일합니다. 앞선 문법 오류 하나가 뒤쪽 줄에 연쇄 오류를 일으키는 경우가 많습니다.

!!! warning "흔한 오해"
    오류 메시지에 찍힌 줄 번호에만 원인이 있다고 단정하기 쉽습니다. 세미콜론(`;`)이나 닫는 중괄호(`}`)가 빠지면 컴파일러가 다음 토큰을 만난 **다음 줄**에서 오류를 보고하는 일이 흔합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/cpp-basics-run-intro.md"

```bash
mkdir -p target
c++ -Wall -Wextra -std=c++20 examples/cpp-basics/install-and-first-run/demo.cpp -o target/demo
./target/demo
```

```cpp
--8<-- "examples/cpp-basics/install-and-first-run/demo.cpp"
```

실행 결과입니다.

```text
--8<-- "examples/cpp-basics/install-and-first-run/demo.expected"
```

코드의 핵심을 짚어 봅니다. `#include <iostream>`은 `std::cout` 선언을 불러옵니다. `int main()`은 프로그램의 시작점이며, `std::`는 표준 라이브러리 이름공간(`namespace`)입니다. `return 0;`은 운영체제에 정상 종료를 알립니다(C++ 표준상 `main` 끝에 도달하면 `return 0;`을 생략해도 0을 반환하지만, 명시해 두면 의도가 분명합니다).

## 직접 해 보기

**4주 학습 계획**을 출력하는 C++20 프로그램을 완성해 봅니다. 뼈대의 `TODO`를 채우세요. 목표 출력은 `4주 계획`과 `총 28일` 두 줄입니다.

```cpp
--8<-- "examples/cpp-basics/install-and-first-run/practice_starter.cpp"
```

1. `int weeks = 4;` 변수를 선언하고 `std::cout << weeks << "주 계획\n";`으로 출력합니다.
2. `weeks * 7`을 계산해 `std::cout << "총 " << (weeks * 7) << "일\n";`으로 출력합니다.
3. 도전: `-Wall -Wextra -std=c++20` 옵션으로 컴파일했을 때 경고가 하나도 나오지 않는지 확인합니다.

??? success "예시 답안"
    ```cpp
    --8<-- "examples/cpp-basics/install-and-first-run/practice_solution.cpp"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/cpp-basics/install-and-first-run/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. `demo.cpp`를 수정하고 저장한 뒤 `./target/demo`만 다시 실행했습니다. 어떤 결과가 나올까요?"
    A) 수정된 코드가 자동으로 반영된다  B) 이전에 컴파일한 옛 실행 파일이 그대로 실행된다  C) 컴파일러가 오류를 낸다  D) 아무 출력도 나오지 않는다

    ??? success "정답과 해설"
        **B**. C++는 컴파일 언어이므로 소스 파일을 수정한 뒤에는 반드시 다시 컴파일해야 새 실행 파일에 변경이 반영됩니다.

??? question "Q2. `-Wall -Wextra -std=c++20` 옵션의 역할을 한 문장으로 설명해 보세요."
    ??? success "정답과 해설"
        ISO C++20 표준 규칙으로 컴파일을 고정하면서(`-std=c++20`), 버그가 되기 쉬운 코드에 대한 주요 경고(`-Wall -Wextra`)를 함께 켜 주는 옵션입니다.

??? question "Q3. 다음 코드의 출력으로 맞는 것은?"
    ```cpp
    std::cout << 2 << " + " << 3 << " = " << (2 + 3) << '\n';
    ```

    A) `2 + 3 = 2 + 3`  B) `235`  C) `2 + 3 = 5`  D) 컴파일 오류

    ??? success "정답과 해설"
        **C**. `<<` 연산자는 왼쪽에서 오른쪽으로 각 값을 문자열로 출력하며, `(2 + 3)`은 먼저 계산된 `5`가 출력됩니다.

??? question "Q4. 컴파일러가 `hello.cpp:5:5: error: expected ';' before 'return'`을 출력했습니다. 가장 먼저 확인해야 할 곳은?"
    ??? success "정답과 해설"
        5번 줄 `return` 직전인 4번 줄 끝에 세미콜론(`;`)이 빠졌는지 먼저 살핍니다. 빠진 세미콜론은 다음 줄에서 보고되는 일이 흔합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. C++ 소스는 `g++` 또는 `clang++`로 실행 파일을 만든 뒤 실행한다.
    2. `.cpp` 파일을 수정하면 반드시 다시 컴파일해야 실행 파일이 갱신된다.
    3. 컴파일할 때는 `-Wall -Wextra -std=c++20` 옵션을 기본으로 붙인다.
    4. `<iostream>`의 `std::cout <<`으로 출력하고, 줄바꿈은 보통 `'\n'`을 쓴다.
    5. 오류 메시지는 `파일:줄:칸` 형식으로 읽고, 여러 오류가 나면 첫 번째 오류부터 고친다.

!!! failure "가장 흔한 실수 3가지"
    - 소스를 수정하고 저장만 한 채 다시 컴파일하지 않고 옛 실행 파일을 실행한다.
    - 문장 끝 세미콜론(`;`)이나 `#include <iostream>`을 빠뜨린다.
    - 경고(`warning`) 메시지를 무시하고 넘어간다.

다음 강의: [01. 변수, auto, 문자열과 입출력](variables-and-io.md)

## 더 읽기

- [GCC 매뉴얼: Warning Options (`-Wall`, `-Wextra`)](https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html)
- [Clang 사용자 매뉴얼](https://clang.llvm.org/docs/UsersManual.html)
- [cppreference: C++20 표준 개요](https://en.cppreference.com/w/cpp/20)
