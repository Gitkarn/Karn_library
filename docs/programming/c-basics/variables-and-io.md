# 01. 변수, 기본 자료형, 입출력

!!! abstract "이 강의의 핵심 한 줄"
    C에서는 변수를 선언할 때 자료형(`int`, `double`, `char`)을 함께 정하고 반드시 초기화한다. `printf`와 `scanf`는 서식 지정자와 변수 타입을 정확히 맞춰야 하며, `scanf`는 `&`와 반환값 확인이 핵심이다.

예상 소요 35분 · 선행 지식 00강 · 확인한 버전 C17 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `int`, `double`, `char` 변수를 선언·초기화하고, 정수 나눗셈과 실수 나눗셈의 차이를 설명한다.
- `printf`에서 `%d`, `%f`(`%.2f`), `%c` 서식 지정자로 값을 원하는 형태로 출력한다.
- `scanf`에 변수의 주소(`&`)를 넘겨 입력을 읽고, 반환값 확인과 `" %c"` 공백 처리를 적용한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```c
#include <stdio.h>
int main(void) {
    int a = 7, b = 2;
    printf("%d\n", a / b);
    printf("%.1f\n", 7.0 / b);
    return 0;
}
```

두 `printf`는 각각 무엇을 출력할까요? `a / b`가 `3.5`가 되지 않는 이유는 무엇일까요? 아래 이론에서 확인해 보세요.

## 이론 1. 변수, 초기화, 세 가지 기본 자료형

**변수**는 값을 저장하는 이름이 붙은 메모리 공간입니다. C에서는 변수를 만들 때 어떤 종류의 값을 담을지 **자료형**을 먼저 적습니다. 입문에서 가장 자주 쓰는 기본 자료형은 세 가지입니다.

| 자료형 | 담는 값 | 예시 | 참고 |
|---|---|---|---|
| `int` | 정수 | `int count = 3;` | 표준 최소 16비트(-32767~32767 이상), 현대 64비트 PC는 보통 32비트 |
| `double` | 부동소수(실수) | `double price = 12.5;` | 소수점 계산의 기본 선택 |
| `char` | 문자 1개(1바이트) | `char grade = 'A';` | 작은따옴표 `'A'` 사용(`"A"`는 문자열) |

정수끼리의 나눗셈은 소수 부분을 버리고 정수 몫만 남깁니다(`7 / 2`는 `3`). 실수 결과를 얻으려면 피연산자 중 하나 이상이 `double`이어야 합니다(`7.0 / 2`는 `3.5`).

함수 안의 지역 변수는 초기값을 주지 않으면 쓰레기 값이 들어 있습니다. 초기화하지 않은 지역 변수를 읽는 것은 **정의되지 않은 동작(UB)**이므로, 선언할 때 `0`, `0.0`, `'?'` 등으로 초기화합니다.

!!! warning "흔한 오해"
    `int`가 모든 환경에서 항상 32비트라고 생각하기 쉽습니다. 표준은 최소 범위만 보장하므로, 정확한 크기가 필요하면 추후 `<stdint.h>`의 `int32_t` 같은 고정 너비 정수형을 씁니다.

## 이론 2. `printf`로 서식 맞춰 출력하기

`printf`는 서식 문자열 안의 `%` 지정자를 뒤따르는 값으로 바꿔 출력합니다.

- `%d`: `int` 값을 10진 정수로 출력합니다.
- `%f`: `double` 값을 소수점 표기로 출력합니다(기본 소수 6자리, `%.2f`는 소수 둘째 자리까지 반올림).
- `%c`: `char` 값을 문자 하나로 출력합니다.

서식 지정자와 값의 자료형이 맞지 않으면 컴파일러가 경고를 내고 실행 결과는 **정의되지 않은 동작**이 됩니다. `-Wall -Wextra` 옵션을 켜 두면 이런 불일치를 컴파일 시점에 바로 잡을 수 있습니다.

!!! warning "흔한 오해"
    `printf`에서 `double`은 `%f`와 `%lf` 모두 가능하지만(C99 이후), `scanf`에서는 `%f`(`float*`)와 `%lf`(`double*`)가 엄격히 다릅니다. 관례상 `printf`에는 `%f`, `scanf`에는 `%lf`를 씁니다.

## 이론 3. `scanf`로 입력받기와 흔한 실수

`scanf`는 표준 입력에서 서식에 맞춰 값을 읽어 변수에 저장합니다. 자주 겪는 함정은 세 가지입니다.

1. **`&` 누락**: `scanf`는 변수에 값을 쓰기 위해 **메모리 주소**가 필요하므로 `scanf("%d", &count)`처럼 `&`를 붙입니다(빠뜨리면 UB).
2. **`double`에 `%f` 사용**: `scanf`에서 `double`은 반드시 **`%lf`**를 써야 합니다(`%f`는 `float`용).
3. **`%c` 앞의 남은 줄바꿈**: `%d`·`%lf`는 앞 공백과 줄바꿈을 건너뛰지만 **`%c`는 공백·줄바꿈(`\n`)도 그대로 읽습니다**. 앞선 줄바꿈을 건너뛰려면 `" %c"`처럼 `%c` 앞에 공백을 넣습니다.

`scanf`는 **성공적으로 변환·대입한 항목 수**를 반환하므로(입력 끝은 `EOF`), `if (scanf("%d %lf %c", &count, &unit_price, &grade) != 3)`처럼 반환값을 확인해야 안전합니다.

!!! warning "흔한 오해"
    `scanf("%d", &x);`가 실패하면 `x`에 `0`이 들어간다고 생각하기 쉽습니다. 실패 시 `scanf`는 `0`을 반환할 뿐 `x`를 바꾸지 않으므로, 변수를 초기화하고 반환값을 검사해야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/c-basics-run-intro.md"

macOS·Linux 셸(bash, zsh)에서는 `<` 리디렉션으로 `.stdin` 파일을 넘길 수 있습니다(PowerShell은 `<`를 지원하지 않아 `Get-Content ... | .\target\demo.exe`를 씁니다). 파일 입력은 화면에 입력 글자가 찍히지 않아 프롬프트 바로 뒤에 다음 출력이 이어집니다.

```bash
mkdir -p target
cc -Wall -Wextra -std=c17 examples/c-basics/variables-and-io/demo.c -o target/demo
./target/demo < examples/c-basics/variables-and-io/demo.stdin
```

```c
--8<-- "examples/c-basics/variables-and-io/demo.c"
```

입력 파일(`demo.stdin`)은 `3 12.5 A` 한 줄입니다. 실행 결과입니다.

```text
--8<-- "examples/c-basics/variables-and-io/demo.expected"
```

확인할 것: `count * unit_price`는 `int`와 `double`의 곱셈이므로 `count`가 `double`로 변환되어 실수 결과 `37.5`가 됩니다. `"%d %lf %c"`에서 `%c` 앞의 공백 덕분에 `12.5`와 `A` 사이의 공백을 건너뛰고 `'A'`를 정확히 읽습니다.

## 직접 해 보기

**이동 기록과 평균 속력**을 계산하는 프로그램을 완성해 봅니다. 뼈대의 `TODO`를 채우세요. 입력 `15 2.5 B`에 대한 목표 출력은 `거리: 15km, 시간: 2.5h, 수단: B`와 `평균 속력: 6.00km/h`입니다. 뼈대의 `(void)km;` 같은 줄은 아직 쓰지 않는 변수 경고를 막기 위한 표시이므로, 코드를 채운 뒤에는 지웁니다.

```c
--8<-- "examples/c-basics/variables-and-io/practice_starter.c"
```

1. `scanf("%d %lf %c", &km, &hours, &mode)`의 반환값이 `3`인지 확인하고, 아니면 오류 메시지를 출력하고 `return 1;`로 종료합니다.
2. `double speed = km / hours;`를 계산해 `%.1f`와 `%.2f`로 목표 출력 형식에 맞춰 출력합니다.
3. 도전: `15 2.5 B` 대신 `abc`를 입력했을 때 오류 메시지가 출력되는지 확인합니다.

??? success "예시 답안"
    ```c
    --8<-- "examples/c-basics/variables-and-io/practice_solution.c"
    ```

    `15 2.5 B`를 입력했을 때의 실행 결과입니다.

    ```text
    --8<-- "examples/c-basics/variables-and-io/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 00강에서 배운 `-Wall -Wextra -std=c17` 옵션을 붙이면 어떤 점이 좋은가요?"
    ??? success "정답과 해설"
        C17 표준으로 컴파일을 고정하면서, `printf`/`scanf` 서식 불일치나 초기화하지 않은 변수 같은 흔한 버그를 컴파일 단계에서 경고로 잡아 줍니다.

??? question "Q2. 다음 정수 나눗셈의 출력은 무엇일까요?"
    `int x = 7; printf("%d", x / 2);`

    A) `3.5`  B) `3`  C) `4`  D) 컴파일 오류

    ??? success "정답과 해설"
        **B**. `x`와 `2`가 모두 `int`이므로 정수 나눗셈이 수행되어 소수 부분이 버려진 `3`이 출력됩니다.

??? question "Q3. `double price = 0.0;`에 `scanf`로 값을 읽는 올바른 호출은?"
    A) `scanf("%f", price);`  B) `scanf("%lf", price);`  C) `scanf("%f", &price);`  D) `scanf("%lf", &price);`

    ??? success "정답과 해설"
        **D**. `scanf`에는 변수 주소(`&price`)를 넘겨야 하고, `double` 자료형의 입력 서식 지정자는 `%lf`입니다.

??? question "Q4. 다음 입력에서 `c`에는 무엇이 저장될까요?"
    입력이 `42\nA`일 때 `scanf("%d%c", &n, &c)`를 실행합니다.

    A) `'A'`  B) `'\n'`  C) `' '`  D) `'4'`

    ??? success "정답과 해설"
        **B**. `%c`는 앞선 공백이나 줄바꿈을 건너뛰지 않으므로 `42` 뒤의 `'\n'`을 그대로 읽습니다. `'A'`를 읽으려면 `"%d %c"`처럼 공백을 넣어야 합니다.

??? question "Q5. 다음 입력에서 `scanf`의 반환값은 무엇일까요?"
    `scanf("%d", &x)`에 사용자가 `abc`를 입력합니다.

    ??? success "정답과 해설"
        `0`입니다. `scanf`는 성공적으로 변환·대입한 항목의 개수를 반환하므로, 정수로 읽을 수 없는 입력이 오면 `0`을 돌려줍니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 기본 자료형은 정수 `int`, 실수 `double`, 문자 `char`이며 지역 변수는 선언 시 초기화한다.
    2. 정수끼리 나누면(`7 / 2`) 소수가 버려지고, 한쪽이 `double`이면(`7.0 / 2`) 실수로 계산된다.
    3. `printf`는 `%d`, `%f`(`%.2f`), `%c`로 타입에 맞춰 출력한다.
    4. `scanf`는 `&변수`로 주소를 넘기고, `double`에는 `%lf`, 공백을 건너뛸 문자에는 `" %c"`를 쓴다.
    5. `scanf`의 반환값(성공한 항목 수)을 확인해 잘못된 입력을 걸러 낸다.

!!! failure "가장 흔한 실수 3가지"
    - `scanf`에서 변수 앞의 `&`를 빠뜨리거나 `double`에 `%f`를 쓴다.
    - `"%d%c"`처럼 써서 직전 입력의 줄바꿈(`\n`)이 `%c`에 들어간다.
    - 초기화하지 않은 지역 변수를 읽거나 `scanf` 반환값을 확인하지 않는다.

다음 강의: [02. 조건문과 반복문](conditionals-and-loops.md)

## 더 읽기

- [cppreference: C 기본 자료형 (Arithmetic types)](https://en.cppreference.com/w/c/language/arithmetic_types)
- [cppreference: `printf` 서식 지정자](https://en.cppreference.com/w/c/io/fprintf)
- [cppreference: `scanf` 입력 서식과 반환값](https://en.cppreference.com/w/c/io/fscanf)
