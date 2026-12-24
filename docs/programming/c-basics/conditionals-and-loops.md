# 02. 조건문과 반복문

!!! abstract "이 강의의 핵심 한 줄"
    C의 조건식은 `0`만 거짓이고 0이 아닌 스칼라 값은 참이다. `switch`는 `break`를 빼먹으면 다음 `case`로 이어지며(fall-through), 반복문은 횟수 중심 `for`·조건 중심 `while`·최소 1회 `do-while`을 구분해 쓴다.

예상 소요 40분 · 선행 지식 01강 · 확인한 버전 C17 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `if` / `else if` / `else`와 비교·논리 연산자(`==`, `&&`, `||`, `!`)로 조건 분기를 작성한다.
- `switch` 문에서 `break`의 역할과 fall-through 주의점을 설명한다.
- `for`, `while`, `do-while`의 차이와 `break`/`continue`의 동작을 구분해 적용한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```c
#include <stdio.h>
int main(void) {
    int x = 1;
    switch (x) {
        case 1: printf("하나 ");
        case 2: printf("둘\n"); break;
    }
}
```

`x`가 `1`일 때 `"하나 "`만 출력될까요, `"하나 둘"`이 출력될까요? 아래 이론에서 확인해 보세요.

## 이론 1. `if` / `else`와 C의 참·거짓

`if` 문은 괄호 안의 조건식이 **참**일 때 본문을 실행합니다. C17에서 스칼라 조건식은 **`0`(또는 널 포인터)만 거짓**이고, 0이 아닌 값(`1`, `-2`, `'A'` 등)은 모두 참으로 평가됩니다. 비교·논리 연산자(`==`, `!=`, `<`, `<=`, `>`, `>=`, `&&`, `||`, `!`)의 결과는 `int`형 `0` 또는 `1`입니다.

`&&`와 `||`는 **단락 평가(short-circuit)**를 수행합니다. 왼쪽만으로 결과가 정해지면 오른쪽을 평가하지 않으므로 `b != 0 && a / b > 2`처럼 0 나눗셈을 막는 데 유용합니다. `bool`·`true`·`false` 이름을 쓰고 싶다면 C17에서는 `<stdbool.h>`를 포함합니다.

!!! warning "흔한 오해"
    `if (x = 5)`처럼 `==` 대신 대입 연산자 `=`를 쓰면 문법 오류가 아니라 `x`에 `5`를 대입하고 참으로 평가됩니다. `-Wall` 옵션을 켜 두면 이런 실수를 컴파일 경고로 잡아 줍니다.

## 이론 2. `switch`와 fall-through 주의

정수형 식의 값에 따라 여러 갈래로 나눌 때는 `switch`가 간결합니다. C17에서 `switch`의 제어식은 **정수형**(`int`, `char` 등)이어야 하고(`double`이나 문자열 불가), 각 `case` 라벨은 **정수 상수식**이어야 합니다.

`switch`는 일치하는 `case`로 점프한 뒤 **`break`를 만날 때까지 아래 `case`를 계속 실행(fall-through)**합니다. 따라서 의도적인 경우가 아니라면 각 `case` 끝에 `break;`를 쓰고, 예외 처리를 위해 `default:`를 둡니다.

!!! warning "흔한 오해"
    `break`를 빼먹으면 문법 오류가 난다고 생각하기 쉽습니다. C 표준에서는 정상 문법이므로 컴파일이 통과하고 예상치 못한 `case`까지 실행됩니다. `-Wextra`를 켜면 암묵적 fall-through 경고를 받을 수 있습니다.

## 이론 3. `for`, `while`, `do-while`과 `break`/`continue`

세 반복문은 용도가 다릅니다.

| 반복문 | 특징 | 자주 쓰는 상황 |
|---|---|---|
| `for (초기화; 조건; 증감)` | 초기값·조건·증감을 한 줄에 묶음 | 횟수나 범위가 정해진 반복 |
| `while (조건)` | 진입 전 조건 검사(0회 실행 가능) | 종료 조건이 외부 입력·상태에 달린 반복 |
| `do { ... } while (조건);` | 본문을 먼저 실행 후 조건 검사(최소 1회) | 자릿수 계산, 최소 1회 메뉴 표시 |

반복문 안에서 **`break`**는 가장 안쪽 반복문(또는 `switch`)을 즉시 빠져나가고, **`continue`**는 현재 회차의 남은 코드를 건너뛰고 다음 회차로 넘어갑니다.

!!! warning "흔한 오해"
    `for` 문에서 `continue`는 증감식을 실행한 뒤 조건을 검사하지만, `while` 문에서 `continue`는 곧바로 조건식으로 돌아갑니다. `while` 안에서 증감 전에 `continue`하면 무한 루프에 빠질 수 있습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/c-basics-run-intro.md"

```bash
mkdir -p target
cc -Wall -Wextra -std=c17 examples/c-basics/conditionals-and-loops/demo.c -o target/demo
./target/demo
```

```c
--8<-- "examples/c-basics/conditionals-and-loops/demo.c"
```

실행 결과입니다.

```text
--8<-- "examples/c-basics/conditionals-and-loops/demo.expected"
```

확인할 것: `for` 문은 `2 + 4 + 6 + 8 = 20`에서 `sum > 12`가 되어 `break`로 종료합니다. `do-while`은 `n = 0`이어도 본문을 1회 실행하므로 자릿수 `1`을 얻습니다.

## 직접 해 보기

1부터 10까지 반복하면서 **3의 배수를 건너뛰고 누적합을 구하되, 합이 20 이상이면 중단**하는 프로그램을 완성합니다. 목표 출력은 `합계: 27, 마지막 숫자: 8`입니다.

```c
--8<-- "examples/c-basics/conditionals-and-loops/practice_starter.c"
```

1. `for (int i = 1; i <= 10; i++)`로 반복하고, `i % 3 == 0`이면 `continue;`로 건너뜁니다.
2. `sum += i; last = i;` 뒤에 `if (sum >= 20) { break; }`를 넣습니다.
3. 반복이 끝난 뒤 `printf("합계: %d, 마지막 숫자: %d\n", sum, last);`로 출력합니다.

??? success "예시 답안"
    ```c
    --8<-- "examples/c-basics/conditionals-and-loops/practice_solution.c"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/c-basics/conditionals-and-loops/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 01강의 다음 호출에서 반환값을 확인하는 이유는 무엇인가요?"
    `scanf("%d %lf", &n, &x)`

    ??? success "정답과 해설"
        `scanf`는 성공적으로 변환·대입한 항목 수를 반환합니다. 예를 들어 첫 값만 변환되면 `n`에 값이 저장되고 반환값은 `1`입니다. 두 값이 모두 저장됐는지 확인하려면 반환값이 `2`인지 검사합니다.

??? question "Q2. C17에서 `if (-2)`의 조건식은 참인가요, 거짓인가요?"
    A) 참  B) 거짓  C) 컴파일 오류  D) 정의되지 않은 동작

    ??? success "정답과 해설"
        **A**. C의 조건식에서는 `0`만 거짓이고, 음수를 포함해 0이 아닌 모든 정수는 참으로 평가됩니다.

??? question "Q3. `switch (x)`에서 `case 1:` 끝에 `break;`를 빠뜨리면 `x == 1`일 때 어떤 일이 일어나나요?"
    A) 컴파일 오류가 난다  B) `switch`를 바로 빠져나간다  C) 아래 `case`의 코드까지 이어서 실행된다  D) 프로그램이 강제 종료된다

    ??? success "정답과 해설"
        **C**. `break`가 없으면 다음 `case`로 그대로 넘어가는 fall-through가 발생합니다.

??? question "Q4. 조건이 처음부터 거짓(`0`)일 때도 본문을 최소 한 번 실행하는 반복문은?"
    A) `for`  B) `while`  C) `do-while`  D) 세 가지 모두 동일

    ??? success "정답과 해설"
        **C**. `do-while`은 본문을 먼저 실행한 뒤 `while (조건);`을 검사하므로 최소 1회 실행됩니다.

??? question "Q5. `while (i < 5)` 안에서 `i++`보다 앞에 `continue;`가 실행되면 어떤 문제가 생길 수 있나요?"
    ??? success "정답과 해설"
        `while`의 `continue`는 조건식 `i < 5`로 바로 이동하므로 `i++`가 실행되지 않아 `i` 값이 바뀌지 않고 무한 루프에 빠질 수 있습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. C 조건식에서는 `0`만 거짓이고, 0이 아닌 스칼라 값은 참이다.
    2. `&&`와 `||`는 단락 평가를 수행하며 비교·논리 연산 결과는 `0` 또는 `1`이다.
    3. `switch`는 정수형 식과 정수 상수 `case`만 허용하며, `break`가 없으면 fall-through된다.
    4. 횟수 중심은 `for`, 진입 전 조건 검사는 `while`, 최소 1회 실행은 `do-while`을 쓴다.
    5. `break`는 반복을 종료하고, `continue`는 이번 회차만 건너뛴다.

!!! failure "가장 흔한 실수 3가지"
    - `if (x == 5)` 대신 `if (x = 5)`로 대입 연산자를 쓴다.
    - `switch`의 `case` 끝에 `break;`를 빠뜨려 의도치 않은 fall-through가 발생한다.
    - `while` 문에서 루프 변수 갱신 전에 `continue;`를 실행해 무한 루프를 만든다.

다음 강의: [03. 함수와 프로그램 나누기](functions-and-headers.md)

## 더 읽기

- [cppreference: `if` / `switch` 선택문](https://en.cppreference.com/w/c/language/switch)
- [cppreference: `for` / `while` / `do-while` 반복문](https://en.cppreference.com/w/c/language/for)
- [cppreference: `break`와 `continue`](https://en.cppreference.com/w/c/language/continue)
