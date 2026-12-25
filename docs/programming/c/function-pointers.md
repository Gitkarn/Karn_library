# 13. 함수 포인터

## 학습 목표

- 반환 타입과 매개변수 타입이 들어 있는 함수 포인터 선언을 읽는다.
- 호환되는 함수를 변수에 넣고 포인터를 통해 호출한다.
- 재할당 동작을 콜백으로 바꿔 실패 처리와 널 포인터 검사를 재현한다.

## 핵심 개념

[12강 동적 메모리](dynamic-memory.md)의 `reserve`는 `realloc`이나 `reject_resize`를 받아 같은 경로에서 성공과 실패를 시험했다. 여기서 두 함수 중 하나를 고르는 값이 함수 포인터다. `void *(*resize)(void *, size_t)`는 다음 순서로 읽는다.

1. `(*resize)`에서 `resize`는 포인터다.
2. 그 뒤의 `(void *, size_t)`는 가리키는 함수의 매개변수 타입이다.
3. 앞의 `void *`는 그 함수의 반환 타입이다.

`typedef void *(*Resize)(void *, size_t);`는 그 포인터 타입에 `Resize`라는 별칭을 붙인다. `resize = decline;`에서는 함수 이름이 함수 포인터로 변환된다. `resize = &realloc;`처럼 주소 연산자를 명시할 수도 있다. `resize(buffer, bytes)`와 `(*resize)(buffer, bytes)`는 둘 다 가리키는 함수를 호출한다.

## 실행 예제

첫 확장에 `decline`을 넘기고 다음 확장에 `realloc`을 넘긴다. 두 호출 뒤에 첫 원소 `7`을 읽을 수 있는지, 두 번째 원소 `9`는 언제부터 읽을 수 있는지 먼저 예상한다.

```c
--8<-- "examples/c/13.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wstrict-prototypes examples/c/13.c -o "$lab_dir/callback"
"$lab_dir/callback"
```

예상 출력

```text
--8<-- "examples/c/expected/13.txt"
```

`decline`은 버퍼를 건드리지 않고 `NULL`을 반환한다. `grow`는 실패하면 호출자의 포인터에 쓰지 않는다. 실제 재할당에 성공하면 `*buffer`를 새 포인터로 갱신한다. 그 뒤 `main`이 두 번째 원소에 `9`를 저장하고 읽는다.

## 시스템 및 CPU 관점

직접 호출은 코드에 호출 대상의 이름이 지정된다. 함수 포인터를 통한 호출은 실행 중 선택한 대상을 사용할 수 있다. 컴파일러가 값이 어느 함수인지 알아내면 직접 호출로 바꾸거나 본문을 펼칠 수도 있다.

## 실습 및 해설

1. **호출 구문을 바꾼다.** `cp examples/c/13.c "$lab_dir/callback-lab.c"`로 복사한다. `grow`의 `resize(*buffer, count * sizeof *next)`를 `(*resize)(*buffer, count * sizeof *next)`로 바꾼다. 위 명령에서 소스 경로를 사본으로 바꾸고 실행하면 같은 두 줄이 나온다.
2. **널 콜백을 거절한다.** 사본을 원본으로 되돌리고 첫 `grow(&buffer, 2, resize)` 직전에 아래 두 줄을 추가한다. 상태와 첫 원소 값을 예측한 뒤 빌드·실행한다.

```c
    bool null_grown = grow(&buffer, 2, NULL);
    printf("null callback: %s first=%d\n", null_grown ? "ok" : "rejected", buffer[0]);
```

추가 출력은 `null callback: rejected first=7`이다. `grow`가 널을 검사한 뒤 반환하므로 호출할 함수가 없고 버퍼도 그대로다.

## 참고 자료

- [C17 투표 초안 N2176 §6.3.2.1, §6.3.2.3, §6.5.2.2, §6.7.6.3, §7.22.3.5](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 함수 포인터와 간접 호출

### 동작 모델

1. 선언으로 콜백의 반환 타입과 매개변수 타입을 정한다.
2. 호출 전에 포인터와 전달할 인자를 검증한다.
3. 선택된 함수의 반환값으로 성공 여부를 처리한다.

### 독립 컴파일러 실험

Linux GCC에서 콜백 선택과 실패 경로를 새니타이저와 함께 실행한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wstrict-prototypes -g -O2 \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/c/13.c -o "$lab_dir/callback-sanitized"
"$lab_dir/callback-sanitized" > "$lab_dir/callback.txt"
diff -u examples/c/expected/13.txt "$lab_dir/callback.txt"
```

### CPU 실행 및 성능 분석

함수 포인터의 타입은 호출자가 인자와 결과를 주고받는 방법에 관여한다. 호환되지 않는 타입으로 캐스팅해 호출하면 정의되지 않은 동작이다. 이 예에서는 `Resize`의 타입과 두 함수의 선언을 일치시킨다.

간접 호출이 기계 코드에 남으면 AArch64에서 레지스터의 주소로 분기하는 `blr`이 쓰일 수 있으며, CPU가 호출 대상을 잘못 예측하면 추가 비용이 생길 수 있다.

### 난이도별 실습 및 해설

**콜백이 유효해도 잘못된 크기는 거절한다.** 원본 사본의 `resize = &realloc;` 직후에 아래 두 줄을 추가한 뒤 빌드·실행한다.

```c
    bool zero_grown = grow(&buffer, 0, resize);
    printf("zero request: %s first=%d\n", zero_grown ? "ok" : "rejected", buffer[0]);
```

추가 출력은 `zero request: rejected first=7`이다. 포인터에 유효한 `realloc`이 들어 있지만, `grow`가 호출 전에 크기 `0`을 거절한다. 콜백의 호환 타입과 호출의 입력 조건을 각각 검사해야 한다.

### 참고 자료

- [14강 전처리기](preprocessor.md)에서 실제 함수를 호출하는 것과 매크로가 호출처럼 보이는 코드를 치환하는 것을 비교한다.
