# 00. 컴파일러 설치와 첫 실행

!!! abstract "이 강의의 핵심 한 줄"
    C 소스 파일(`.c`)은 컴파일러(`gcc` 또는 `clang`)로 실행 파일로 번역한 뒤 실행한다. 처음부터 `-Wall -Wextra -std=c17` 옵션을 켜 두면 실수를 실행 전에 훨씬 빨리 잡을 수 있다.

예상 소요 30분 · 선행 지식 없음(터미널을 처음 써도 됩니다) · 확인한 버전 C17 (GCC 15.2 / Clang)

## 이번 강의의 목표

- 터미널에서 `gcc --version` 또는 `clang --version`으로 C 컴파일러 설치를 확인한다.
- `-Wall -Wextra -std=c17` 옵션을 붙여 C17 프로그램을 컴파일하고 실행한다.
- 컴파일러가 출력하는 오류(`error`)와 경고(`warning`) 메시지에서 파일 이름, 줄 번호, 원인을 읽는다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```c
#include <stdio.h>

int main(void) {
    printf("Hello, C!\n");
    return 0;
}
```

이 코드를 실행하면 화면에 무엇이 나올까요? `\n`과 `return 0;`은 각각 어떤 역할을 할까요? 아래 이론과 예시에서 확인해 보세요.

## 이론 1. C 컴파일러와 번역·실행 흐름

사람이 읽는 C **소스 코드**(`.c` 파일)는 컴퓨터가 그대로 실행하지 못합니다. **컴파일러**가 소스 코드를 기계어 명령으로 번역하고 필요한 표준 라이브러리와 연결(링킹)해 **실행 파일**을 만듭니다. 그다음에야 만든 실행 파일을 터미널에서 실행합니다.

대표적인 C 컴파일러는 두 가지입니다.

| 컴파일러 | 특징 |
|---|---|
| `gcc` | GNU Compiler Collection. Linux 배포판과 Windows(MSYS2/MinGW)에서 널리 쓰인다 |
| `clang` | LLVM 기반 컴파일러. macOS(Xcode Command Line Tools)와 Linux에서 널리 쓰인다 |

일반적으로 Linux와 macOS에서는 `cc` 명령이 시스템 기본 C 컴파일러(`gcc` 또는 `clang`)를 가리킵니다. 다만 운영체제나 환경에 따라 `cc`가 설치되어 있지 않을 수 있으므로, 설치 뒤 직접 버전을 확인해야 합니다.

!!! warning "흔한 오해"
    소스 파일(`.c`)을 수정하고 저장하기만 하면 프로그램이 바뀐다고 생각하기 쉽습니다. C에서는 코드를 고칠 때마다 **다시 컴파일**해야 실행 파일에 변경 사항이 반영됩니다.

## 이론 2. 설치 확인과 필수 컴파일 옵션

컴파일러 설치 방법은 운영체제마다 다릅니다. Linux(Ubuntu/Debian)는 `build-essential` 패키지, macOS는 `xcode-select --install`, Windows는 MSYS2(MinGW-w64)나 Visual Studio Build Tools 같은 공식 배포 경로를 따르세요. 설치 후 새 터미널 창을 열어 버전을 확인합니다.

```bash
gcc --version
# 또는 macOS/Clang 환경이라면
clang --version
```

버전 정보가 출력되면 준비가 끝난 것입니다. C 코드를 컴파일할 때는 파일 이름만 넘기지 말고 다음 세 옵션을 함께 쓰는 습관을 들입니다.

- `-std=c17`: ISO C17 표준 규칙으로 컴파일합니다. 컴파일러마다 기본 표준 버전이 다를 수 있으므로 버전을 명시하면 환경 차이를 줄일 수 있습니다.
- `-Wall -Wextra`: 문법 오류는 아니지만 버그가 되기 쉬운 코드(초기화하지 않은 변수 사용, 쓰지 않는 변수 등)에 대해 경고(`warning`)를 켜 줍니다.
- `-o 이름`: 생성할 실행 파일의 경로와 이름을 지정합니다. 생략하면 유닉스 계열에서는 보통 `a.out`, Windows(MinGW 등)에서는 `a.exe`가 만들어집니다.

```bash
gcc -Wall -Wextra -std=c17 hello.c -o hello
./hello
```

Windows PowerShell이나 명령 프롬프트에서는 `./hello` 대신 `.\hello.exe`를 실행합니다.

!!! warning "흔한 오해"
    `-Wall`이라는 이름 때문에 "모든 경고가 전부 켜진다"고 오해하기 쉽습니다. 실제로 `-Wall`은 자주 도움이 되는 기본 경고 묶음만 켜며, `-Wextra`를 함께 붙여야 더 많은 잠재적 실수를 잡아 줍니다.

## 이론 3. 오류(error)와 경고(warning) 메시지 읽기

컴파일러 메시지는 대부분 **`파일이름:줄번호:칸번호: 종류: 설명`** 형식을 따릅니다. 세미콜론(`;`)을 빠뜨렸을 때의 출력 예입니다.

```text
hello.c:5:5: error: expected ';' before 'return'
    4 |     printf("Hello, C!\n")
      |                          ^
      |                          ;
    5 |     return 0;
      |     ~~~~~~
```

- `error:`는 번역이 실패했다는 뜻이며, 실행 파일이 만들어지지 않습니다. 위 메시지는 5번 줄 `return` 앞에 `;`가 빠졌다고 알려 줍니다(실제 빠진 곳은 바로 윗줄 4번 줄 끝입니다).
- `warning:`은 실행 파일이 만들어질 수도 있지만, 의도와 다르게 동작할 가능성이 높다는 신호입니다. 입문 단계에서는 경고도 오류처럼 취급해 모두 고치는 편이 안전합니다.
- 오류가 여러 줄 쏟아질 때는 **맨 첫 번째 오류**부터 고치고 다시 컴파일합니다. 앞의 문법 오류 하나가 뒤쪽 줄까지 연쇄 오류를 만드는 경우가 많기 때문입니다.

!!! warning "흔한 오해"
    오류 메시지에 적힌 줄 번호에만 문제가 있다고 단정하기 쉽습니다. 세미콜론이나 닫는 괄호 `}`가 빠진 경우, 컴파일러는 다음 토큰을 만난 **다음 줄**에서야 오류를 보고하는 일이 흔합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/c-basics-run-intro.md"

```bash
mkdir -p target
cc -Wall -Wextra -std=c17 examples/c-basics/install-and-first-run/demo.c -o target/demo
./target/demo
```

```c
--8<-- "examples/c-basics/install-and-first-run/demo.c"
```

실행 결과입니다.

```text
--8<-- "examples/c-basics/install-and-first-run/demo.expected"
```

코드의 핵심을 짚어 봅니다. `#include <stdio.h>`는 `printf` 같은 표준 입출력 함수의 선언을 불러옵니다. `int main(void)`는 프로그램이 시작하는 함수이며, `printf` 안의 `\n`은 줄바꿈 문자, `%d`는 뒤의 정수 값을 10진수로 끼워 넣는 자리표시자입니다. `return 0;`은 운영체제에 "정상 종료"를 알립니다(C99 이후 `main` 끝에서 `return 0;`을 생략해도 0을 반환하도록 표준이 정하지만, 명시해 두면 의도가 분명합니다).

## 직접 해 보기

**4주 학습 계획**을 출력하는 프로그램을 완성해 봅니다. 뼈대의 `TODO`를 채우세요. 목표 출력은 `4주 계획`과 `총 28일` 두 줄입니다.

```c
--8<-- "examples/c-basics/install-and-first-run/practice_starter.c"
```

1. `int weeks = 4;` 변수를 선언하고 `printf("%d주 계획\n", weeks);`로 출력합니다.
2. `weeks * 7`을 계산해 `printf("총 %d일\n", weeks * 7);`로 출력합니다.
3. 도전: `-Wall -Wextra -std=c17` 옵션으로 컴파일했을 때 경고가 하나도 나오지 않는지 확인합니다.

??? success "예시 답안"
    ```c
    --8<-- "examples/c-basics/install-and-first-run/practice_solution.c"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/c-basics/install-and-first-run/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. C 소스 파일(`demo.c`)을 수정하고 저장한 뒤 `./target/demo`만 다시 실행했습니다. 어떤 결과가 나올까요?"
    A) 수정된 코드가 자동으로 반영된다  B) 이전 컴파일 결과(옛 실행 파일)가 그대로 실행된다  C) 컴파일러가 오류를 낸다  D) 아무 출력도 나오지 않는다

    ??? success "정답과 해설"
        **B**. C는 컴파일 언어이므로 소스 파일을 고친 뒤에는 반드시 다시 컴파일해야 새 실행 파일이 만들어집니다.

??? question "Q2. `-Wall -Wextra -std=c17` 옵션의 역할을 한 문장으로 설명해 보세요."
    ??? success "정답과 해설"
        ISO C17 표준 규칙으로 컴파일하면서(`-std=c17`), 버그가 되기 쉬운 코드에 대한 주요 경고(`-Wall -Wextra`)를 함께 켜 주는 옵션입니다.

??? question "Q3. `printf("%d + %d = %d\n", 2, 3, 2 + 3);`의 출력으로 맞는 것은?"
    A) `%d + %d = %d`  B) `2 + 3 = 2 + 3`  C) `2 + 3 = 5`  D) `5`

    ??? success "정답과 해설"
        **C**. 세 개의 `%d` 자리에 뒤의 인자 `2`, `3`, `2 + 3`(계산 결과 `5`)이 순서대로 들어가 `2 + 3 = 5`가 출력됩니다.

??? question "Q4. 컴파일러가 `hello.c:5:5: error: expected ';' before 'return'`을 출력했습니다. 가장 먼저 확인해야 할 곳은?"
    ??? success "정답과 해설"
        5번 줄 `return` 바로 앞, 즉 4번 줄 끝에 세미콜론(`;`)이 빠졌는지 확인합니다. 누락된 세미콜론은 다음 줄에서 보고되는 경우가 많습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. C 프로그램은 컴파일러(`gcc` 또는 `clang`)로 실행 파일을 만든 뒤 실행한다.
    2. 소스를 수정하면 반드시 다시 컴파일해야 변경 내용이 실행 파일에 반영된다.
    3. 컴파일할 때는 `-Wall -Wextra -std=c17` 옵션을 기본으로 붙인다.
    4. 오류 메시지는 `파일:줄:칸` 형식으로 읽고, 여러 오류가 나면 맨 첫 번째 오류부터 고친다.
    5. `#include <stdio.h>`로 `printf`를 불러오고, `int main(void)`에서 실행이 시작된다.

!!! failure "가장 흔한 실수 3가지"
    - 소스를 고치고 저장만 한 채 다시 컴파일하지 않고 옛 실행 파일을 실행한다.
    - 문장 끝 세미콜론(`;`)이나 `#include <stdio.h>`를 빠뜨린다.
    - 경고(`warning`) 메시지를 무시하고 넘어간다.

다음 강의: **01. 변수, 기본 자료형, 입출력**

## 더 읽기

- [GCC 매뉴얼: Warning Options (`-Wall`, `-Wextra`)](https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html)
- [Clang 사용자 매뉴얼](https://clang.llvm.org/docs/UsersManual.html)
- [cppreference: C 언어 표준 개요 (C17)](https://en.cppreference.com/w/c/17)
