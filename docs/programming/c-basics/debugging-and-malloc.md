# 07. 디버깅과 동적 메모리 맛보기

!!! abstract "이 강의의 핵심 한 줄"
    실행 중에 크기가 정해지는 메모리는 `malloc`으로 요청해 `NULL`을 검사하고 `free`로 해제하며, AddressSanitizer와 UBSan으로 누수·이중 해제·범위 밖 접근을 실행 시점에 바로 잡는다.

예상 소요 40분 · 선행 지식 06강 · 확인한 버전 C17 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `malloc`과 `free`로 동적 메모리를 할당·해제하고 `NULL` 검사와 `malloc(0)`·`free(NULL)`의 표준 규칙을 이해한다.
- 메모리 누수, 이중 해제, 해제 후 사용, 범위 밖 접근을 `-fsanitize=address,undefined`로 탐지한다.
- C 입문(00~07강)을 마무리하고 기존 C 심화 시리즈로 이어서 학습할 경로를 파악한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```c
#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int *p = malloc(3 * sizeof(*p));
    if (p == NULL) { return 1; }
    p[0] = 10; p[1] = 20; p[2] = 30;
    printf("%d\n", p[0] + p[1] + p[2]);
    free(p); p = NULL; free(p); }
```

마지막 `free(p);`는 오류를 일으킬까요, 안전하게 넘어갈까요? 아래 이론에서 확인해 보세요.

## 이론 1. `malloc`, `NULL` 검사, `free`

일반 지역 배열은 함수가 끝나면 자동으로 사라지지만, 실행 시점에 크기가 정해지거나 함수 밖에서도 유지해야 하는 데이터는 `<stdlib.h>`의 **`malloc`**으로 동적 메모리(힙)를 요청합니다.

```c
size_t count = 5;
int *nums = malloc(count * sizeof(*nums));
if (nums == NULL) { fprintf(stderr, "할당 실패\n"); return 1; }
/* ... nums[0] .. nums[count - 1] 사용 ... */
free(nums);
nums = NULL;
```

- `malloc`은 요청한 바이트 수만큼 초기화되지 않은 메모리를 돌려주며, 실패하면 `NULL`을 반환합니다. 사용 전 반드시 `NULL`을 검사해야 합니다. (0으로 초기화된 메모리가 필요하면 `calloc`을 씁니다.)
- **C17 표준 예외 조건**: `malloc(0)`의 반환값은 **구현 정의(implementation-defined)**입니다. `NULL`을 돌려줄 수도 있고, 역참조해서는 안 되지만 `free`에 넘길 수 있는 고유한 포인터를 돌려줄 수도 있습니다. 따라서 개수가 `0`일 수 있다면 할당 전에 `if (count == 0)`으로 분기하는 편이 안전합니다.
- **C17 표준 보장**: `free(NULL)`은 아무 일도 하지 않는 안전한 호출(no-op)입니다. `free(nums)` 뒤에 `nums = NULL;`로 덮어쓰면 같은 변수를 실수로 한 번 더 `free`하는 사고를 막는 데 도움이 됩니다(단, 다른 포인터 변수에 주소를 복사해 둔 경우까지 막아 주지는 않습니다).

!!! warning "흔한 오해"
    `malloc`으로 받은 메모리가 자동으로 `0`으로 채워져 있다고 생각하기 쉽습니다. `malloc`은 내용을 초기화하지 않으므로, 값을 쓰기 전에 읽으면 정의되지 않은 동작(UB)이 될 수 있습니다.

## 이론 2. 대표적인 메모리 버그와 ASan·UBSan

동적 메모리를 다룰 때 가장 흔한 버그 네 가지는 모두 치명적이며, 겉으로 멀쩡해 보이다가 나중에 충돌하기도 합니다.

- **메모리 누수(memory leak)**: `malloc`으로 받은 메모리를 `free`하지 않고 포인터를 잃어버리는 것.
- **이중 해제(double free)**: 이미 `free`한 주소를 다시 `free`하는 것 (UB).
- **해제 후 사용(use-after-free)**: `free`한 뒤 그 포인터로 메모리를 읽거나 쓰는 것 (UB).
- **범위 밖 접근(heap buffer overflow)**: `count`개만 할당했는데 `nums[count]`에 접근하는 것 (UB).

컴파일할 때 **AddressSanitizer(ASan)**와 **UndefinedBehaviorSanitizer(UBSan)**를 켜면 실행 중에 이런 버그를 즉시 잡아 원인과 줄 번호를 출력합니다.

```bash
cc -Wall -Wextra -std=c17 -g -fsanitize=address,undefined demo.c -o target/demo
./target/demo
```

- ASan은 힙·스택 범위 밖 접근, 해제 후 사용, 이중 해제를 탐지하며, 지원 환경에서는 LeakSanitizer로 메모리 누수도 함께 보고합니다.
- UBSan은 부호 있는 정수 오버플로, 0으로 나누기, `NULL` 역참조 같은 정의되지 않은 동작을 탐지합니다.

!!! warning "흔한 오해"
    새니타이저로 실행해 오류가 안 나면 버그가 전혀 없다고 생각하기 쉽습니다. 새니타이저는 **실제로 실행된 경로**만 검사하는 동적 도구이므로, 실행되지 않은 분기의 버그까지 증명해 주지는 않습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/c-basics-run-intro.md"

```bash
mkdir -p target
cc -Wall -Wextra -std=c17 -g -fsanitize=address,undefined examples/c-basics/debugging-and-malloc/demo.c -o target/demo
./target/demo
```

```c
--8<-- "examples/c-basics/debugging-and-malloc/demo.c"
```

실행 결과입니다.

```text
--8<-- "examples/c-basics/debugging-and-malloc/demo.expected"
```

확인할 것: `malloc` 반환값의 `NULL`을 검사하고 `0..count-1` 범위만 접근한 뒤 `free(nums); nums = NULL;`로 정리했습니다. 뒤이어 호출한 `free(nums)`는 `free(NULL)`이므로 ASan/UBSan에서도 오류 없이 통과합니다.

## 직접 해 보기

`1`부터 `n`까지의 정수를 동적 배열에 채워 반환하는 `make_range(size_t n)`을 작성합니다. `n == 0`이거나 `malloc`이 실패하면 `NULL`을 반환하고, 호출 쪽(`main`)에서 합계를 출력한 뒤 `free`로 해제합니다. 목표 출력은 `1..4 합계: 10`입니다.

```c
--8<-- "examples/c-basics/debugging-and-malloc/practice_starter.c"
```

1. `make_range`에서 `n == 0`이면 `NULL`을 반환하고, `malloc(n * sizeof(*arr))` 결과가 `NULL`인지 검사합니다.
2. 반복문으로 `arr[i] = (int)(i + 1);`을 채운 뒤 `arr`를 반환합니다.
3. `main`에서 `make_range(n)`의 반환값이 `NULL`이 아닌지 확인하고, 합계를 출력한 뒤 `free(vals); vals = NULL;`로 정리합니다.

??? success "예시 답안"
    ```c
    --8<-- "examples/c-basics/debugging-and-malloc/practice_solution.c"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/c-basics/debugging-and-malloc/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 06강에서 `fopen`이 실패했을 때 반환하는 값과, 그때 `fclose`를 호출하면 안 되는 이유는?"
    ??? success "정답과 해설"
        `fopen`은 실패 시 `NULL`을 반환하며, `fclose(NULL)`은 정의되지 않은 동작(UB)이기 때문입니다.

??? question "Q2. C17 표준에서 `malloc(0)`의 반환값에 대한 설명으로 맞는 것은?"
    A) 항상 `NULL`이다  B) 항상 역참조 가능한 1바이트 포인터다  C) 구현 정의(`NULL` 또는 역참조 불가·`free` 가능한 고유 포인터)다  D) 컴파일 오류다

    ??? success "정답과 해설"
        **C**. C17 표준은 `malloc(0)`의 반환값을 구현 정의로 두므로, 크기가 `0`일 수 있다면 할당 전에 먼저 확인하는 편이 안전합니다.

??? question "Q3. `free(NULL)`을 호출하면 어떤 일이 벌어지나요?"
    A) 정의되지 않은 동작(UB)이다  B) 아무 일도 하지 않고 안전하게 반환한다  C) 프로그램이 즉시 종료된다  D) 컴파일 오류가 난다

    ??? success "정답과 해설"
        **B**. C 표준은 `free(NULL)`을 아무 동작도 하지 않는 안전한 호출로 보장합니다.

??? question "Q4. 이미 `free`한 포인터로 메모리에 다시 값을 쓰는 버그의 이름과 이를 실행 중에 잡아 주는 도구는?"
    A) 메모리 누수 / `printf`  B) 해제 후 사용(use-after-free) / AddressSanitizer(ASan)  C) 이중 해제 / `sizeof`  D) 패딩 / `typedef`

    ??? success "정답과 해설"
        **B**. 해제된 메모리에 다시 접근하는 것은 use-after-free(UB)이며 `-fsanitize=address`로 실행 시점에 탐지할 수 있습니다.

??? question "Q5. `-fsanitize=address,undefined`로 실행해 오류가 안 났다면 프로그램에 메모리 버그가 전혀 없다고 장담할 수 있나요?"
    ??? success "정답과 해설"
        아닙니다. 새니타이저는 실제로 실행된 경로의 오류를 탐지하는 동적 분석 도구이므로, 테스트에서 지나가지 않은 분기나 입력에 숨은 버그까지 모두 증명해 주지는 않습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `malloc`은 실패 시 `NULL`을 반환하고 메모리를 초기화하지 않으므로 사용 전 `NULL` 검사와 값 초기화가 필요하다.
    2. `malloc(0)`은 구현 정의이므로 크기가 `0`일 수 있는 경우 할당 전에 확인한다.
    3. `free(NULL)`은 안전하지만, 이중 해제·해제 후 사용·범위 밖 접근은 모두 UB다.
    4. 개발·테스트 단계에서 `-g -fsanitize=address,undefined`를 켜면 메모리·UB 버그를 빠르게 찾을 수 있다.
    5. C 입문(00~07강)을 마쳤다면 [C (심화) 시리즈](../c/index.md)에서 메모리 모델·동적 할당·UB·성능으로 이어서 학습할 수 있다.

!!! failure "가장 흔한 실수 3가지"
    - `malloc` 반환값의 `NULL` 검사를 생략하고 바로 역참조한다.
    - `free`를 잊어 메모리를 누수시키거나, 이미 해제한 포인터를 다시 `free`·역참조한다.
    - `malloc(n)`처럼 `sizeof(*ptr)`를 곱하지 않아 바이트 수가 부족한 버퍼를 만든다.

다음 학습: [C (심화) 시리즈 개요](../c/index.md)

## 더 읽기

00~07강을 마쳤다면 시스템 수준의 C를 다루는 **[C (심화) 시리즈](../c/index.md)**로 이어서 학습할 수 있습니다.

- [C (심화) 07. 포인터](../c/pointers.md) · [09. 구조체](../c/structs.md) · [16. 정렬과 패딩](../c/alignment-and-padding.md)
- [C (심화) 12. 동적 메모리](../c/dynamic-memory.md) · [18. 정의되지 않은 동작](../c/undefined-behavior.md) · [19. 캐시와 지역성](../c/cache-and-locality.md)
- [cppreference: `malloc`](https://en.cppreference.com/w/c/memory/malloc)
