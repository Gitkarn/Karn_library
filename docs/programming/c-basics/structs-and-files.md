# 06. 구조체와 파일 입출력

!!! abstract "이 강의의 핵심 한 줄"
    `struct`로 서로 다른 타입의 데이터를 한 단위로 묶고, `fopen`·`fprintf`·`fgets`·`fclose`로 텍스트 파일을 읽고 쓰며 모든 입출력 호출의 오류를 확인한다.

예상 소요 40분 · 선행 지식 05강 · 확인한 버전 C17 (GCC 15.2 / Clang)

## 이번 강의의 목표

- `struct`와 `typedef`로 사용자 정의 자료형을 만들고 `.`과 `->` 연산자로 멤버에 접근한다.
- `fopen`·`fprintf`·`fgets`·`fclose`로 텍스트 파일을 쓰고 한 줄씩 읽는다.
- `fopen`의 `NULL` 반환, `fgets`의 종료 조건(`feof`/`ferror`), `fclose`의 반환값을 확인해 입출력 오류를 처리한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```c
#include <stdio.h>
typedef struct { char name[16]; int score; } Student;
int main(void) {
    Student s = {.name = "Minji", .score = 88};
    Student *p = &s;
    p->score += 5;
    printf("%d\n", s.score);
}
```

`printf`는 `88`을 출력할까요, `93`을 출력할까요? 아래 이론에서 확인해 보세요.

## 이론 1. `struct` 정의와 멤버 접근 (`.`, `->`)

학생의 이름(`char[32]`)과 점수(`int`)처럼 관련 있는 데이터를 하나로 묶을 때 **구조체(`struct`)**를 사용합니다. `typedef`를 함께 쓰면 `struct Student` 대신 `Student`로 짧게 쓸 수 있습니다.

```c
typedef struct { char name[32]; int score; } Student;

Student s = {.name = "Minji", .score = 88}; /* 지정 초기화(C99/C17) */
Student *p = &s;
s.score = 90;      /* 구조체 값의 멤버 접근: . */
p->score += 3;     /* 구조체 포인터의 멤버 접근: -> ((*p).score와 동일) */
```

- 지정 초기화에서 생략한 멤버는 `0`(포인터는 `NULL`)으로 초기화됩니다.
- 함수에 구조체를 값으로 넘기면 전체가 복사되므로, 원본을 수정하거나 복사를 줄이려면 `Student *` 또는 읽기 전용 `const Student *`로 주소를 넘깁니다.

!!! warning "흔한 오해"
    `sizeof(Student)`가 멤버 크기의 단순 합과 항상 같다고 생각하기 쉽습니다. 컴파일러는 메모리 정렬(alignment)을 위해 멤버 사이·끝에 패딩(padding) 바이트를 넣을 수 있으므로, 구조체 크기는 `sizeof`로 직접 확인해야 합니다. 자세한 내용은 [C (심화) 09. 구조체](../c/structs.md)와 [16. 정렬과 패딩](../c/alignment-and-padding.md)에서 다룹니다.

## 이론 2. 파일 열기와 쓰기 (`fopen`, `fprintf`, `fclose`)

`<stdio.h>`의 `fopen`은 파일을 열고 스트림을 가리키는 `FILE *`를 돌려줍니다. 경로가 잘못되었거나 권한이 없으면 `NULL`을 반환하므로 **반드시 `NULL` 검사를 해야 합니다**.

```c
FILE *fp = fopen("/tmp/sample.txt", "w");
if (fp == NULL) { perror("fopen failed"); return 1; }
fprintf(fp, "%s %d\n", s.name, s.score);
if (fclose(fp) != 0) { perror("fclose failed"); return 1; }
```

- `"w"` 모드는 파일이 없으면 새로 만들고, 이미 있으면 기존 내용을 비운 뒤 처음부터 씁니다. 기존 내용 뒤에 붙이려면 `"a"`, 읽기 전용으로 열려면 `"r"`을 씁니다.
- `fclose(fp)`는 버퍼에 남아 있던 출력이 파일에 반영되도록 마무리하고 자원을 해제합니다. 실패하면 `EOF`를 반환합니다.

!!! warning "흔한 오해"
    `fopen`이 `NULL`을 돌려주어도 `fclose(fp)`를 호출하면 안전하다고 생각하기 쉽습니다. `fclose(NULL)`은 **정의되지 않은 동작(UB)**이므로, `fp == NULL`일 때는 `fclose`를 호출하지 않고 바로 오류를 처리해야 합니다.

## 이론 3. 파일 한 줄씩 읽기와 오류 검사 (`fgets`, `ferror`)

텍스트 파일을 읽을 때는 버퍼 크기를 함께 넘기는 `fgets(buf, (int)sizeof(buf), fp)`가 안전합니다. `fgets`는 최대 `sizeof(buf) - 1`바이트를 읽고 끝에 `'\0'`을 붙입니다. 줄바꿈 문자 `'\n'`을 만나면 버퍼 공간이 남는 한 함께 저장하고 멈춥니다.

```c
char line[64];
while (fgets(line, (int)sizeof(line), fp) != NULL) {
    printf("%s", line);
}
if (ferror(fp)) {
    perror("read error");
}
```

`fgets`가 `NULL`을 반환하는 이유는 두 가지입니다: 파일 끝(EOF)에 도달했거나, 실제 읽기 오류가 발생한 경우입니다. 반복이 끝난 뒤 `ferror(fp)`로 오류 여부를 확인하면 정상 종료(EOF)와 읽기 실패를 구분할 수 있습니다.

!!! warning "흔한 오해"
    `fgets`가 줄 끝의 `'\n'`을 자동으로 제거해 준다고 생각하기 쉽습니다. 버퍼 공간이 남으면 `'\n'`도 문자열에 포함되므로, 문자열 비교 전에는 필요에 따라 끝의 `'\n'`을 제거해야 합니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/c-basics-run-intro.md"

```bash
mkdir -p target
cc -Wall -Wextra -std=c17 examples/c-basics/structs-and-files/demo.c -o target/demo
./target/demo
```

```c
--8<-- "examples/c-basics/structs-and-files/demo.c"
```

실행 결과입니다.

```text
--8<-- "examples/c-basics/structs-and-files/demo.expected"
```

확인할 것: `add_bonus(&s1, 5)`가 `s->score`로 원본 점수를 `93`으로 바꾸었고, `/tmp` 임시 파일에 쓴 두 줄을 `fgets`로 다시 읽어 출력한 뒤 `remove(path)`로 정리했습니다.

## 직접 해 보기

책 제목과 쪽수를 담는 `Book` 구조체를 정의하고, `/tmp/c_basics_06_practice.txt`에 `"C Basics (180p)\n"`을 저장한 뒤 다시 읽어 출력하고 임시 파일을 삭제합니다.

```c
--8<-- "examples/c-basics/structs-and-files/practice_starter.c"
```

1. `typedef struct { char title[32]; int pages; } Book;`를 정의합니다.
2. `save_book`에서 포인터 `NULL` 여부와 `b->pages <= 0`을 검사한 뒤, `fopen(path, "w")` → `fprintf` → `fclose` 순서로 쓰고 오류 여부를 확인합니다.
3. `main`에서 `save_book`으로 저장한 뒤 `"r"` 모드로 열어 `fgets`로 첫 줄을 출력하고 `fclose`와 `remove(path)`를 호출합니다.

??? success "예시 답안"
    ```c
    --8<-- "examples/c-basics/structs-and-files/practice_solution.c"
    ```

    실행 결과입니다.

    ```text
    --8<-- "examples/c-basics/structs-and-files/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. (복습) 05강에서 함수가 호출 쪽 변수를 바꾸기 위해 포인터를 받을 때, 역참조 전에 반드시 확인해야 하는 것은?"
    ??? success "정답과 해설"
        포인터가 `NULL`인지 여부(`p == NULL`)입니다. `NULL` 포인터를 역참조하면 정의되지 않은 동작(UB)이 발생합니다.

??? question "Q2. 구조체 포인터 `Student *p = &s;`가 있을 때 `p->score`와 같은 표현은?"
    A) `*p.score`  B) `(*p).score`  C) `&p.score`  D) `p.score`

    ??? success "정답과 해설"
        **B**. `.` 연산자가 `*`보다 우선순위가 높으므로 괄호로 묶은 `(*p).score`가 `p->score`와 같습니다.

??? question "Q3. 이미 내용이 들어 있는 파일을 `fopen(path, "w")`로 열면 어떻게 되나요?"
    A) 기존 내용 뒤에 이어 쓴다  B) 항상 `NULL`을 반환한다  C) 기존 내용을 비우고 처음부터 쓴다  D) 읽기 전용으로 열린다

    ??? success "정답과 해설"
        **C**. `"w"` 모드는 기존 파일의 내용을 비웁니다(truncate). 뒤에 이어 쓰려면 `"a"` 모드를 사용해야 합니다.

??? question "Q4. `fgets(buf, (int)sizeof(buf), fp)`가 `NULL`을 반환했을 때 정상적인 파일 끝(EOF)과 읽기 오류를 구분하는 함수는?"
    A) `ferror(fp)` / `feof(fp)`  B) `strlen(buf)`  C) `fclose(fp)`  D) `remove(path)`

    ??? success "정답과 해설"
        **A**. `fgets`는 EOF와 읽기 오류 모두 `NULL`을 돌려주므로 `ferror(fp)`(또는 `feof(fp)`)로 원인을 구분합니다.

??? question "Q5. `fopen`이 `NULL`을 반환했을 때 `fclose(fp)`를 호출하면 왜 안 되나요?"
    ??? success "정답과 해설"
        `fclose(NULL)`은 C 표준에서 정의되지 않은 동작(UB)이기 때문입니다. `fp == NULL`이면 즉시 오류를 처리하고 반환해야 합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `typedef struct { ... } Name;`으로 관련 데이터를 묶고, 값은 `.`, 포인터는 `->`로 멤버에 접근한다.
    2. 구조체 크기는 패딩 때문에 멤버 크기 합보다 클 수 있으므로 `sizeof`로 확인한다.
    3. `fopen`은 실패 시 `NULL`을 반환하므로 사용 전에 반드시 검사한다.
    4. 텍스트 줄 읽기는 버퍼 크기를 제한하는 `fgets`를 쓰고, 종료 뒤 `ferror`로 오류를 확인한다.
    5. 연 파일은 `fclose`로 닫고 반환값이 `0`인지 확인하며, `NULL`은 `fclose`에 넘기지 않는다.

!!! failure "가장 흔한 실수 3가지"
    - `fopen` 반환값이 `NULL`인지 확인하지 않고 바로 `fprintf`나 `fgets`를 호출한다.
    - `"w"` 모드로 기존 파일을 열어 의도치 않게 내용을 지운다.
    - `fclose`를 빼먹어 출력 버퍼가 파일에 완전히 기록되지 않거나 파일 디스크립터가 누수된다.

다음 강의: [07. 디버깅과 동적 메모리 맛보기](debugging-and-malloc.md)

## 더 읽기

- [C (심화) 09. 구조체](../c/structs.md)
- [C (심화) 16. 정렬과 패딩](../c/alignment-and-padding.md)
- [cppreference: `fopen`](https://en.cppreference.com/w/c/io/fopen)
