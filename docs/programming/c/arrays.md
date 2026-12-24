# 06. 배열

## 학습 목표

- 실제 배열에서 전체 크기와 원소 하나의 크기로 길이를 구한다.
- 함수에 첫 원소의 주소와 길이를 함께 전달한다.
- 첫 원소, 마지막 원소, 배열 끝 바로 다음 인덱스의 처리 결과를 예측한다.

## 핵심 개념

[05강 함수](functions.md)에서 인자는 값으로 전달됐다. 배열 이름을 함수 호출의 인자로 사용하면 보통 첫 원소를 가리키는 포인터로 변환되고, 그 주소 값이 전달된다. 함수 매개변수에 `const int values[]`라고 써도 함수 안의 타입은 `const int *`로 조정된다. 그 포인터의 `sizeof`로는 배열 원소 수를 복원할 수 없다.

배열을 선언한 곳에서 `sizeof values`는 배열 전체의 바이트 수이고 `sizeof values[0]`은 한 원소의 바이트 수다. 두 값의 몫을 구해 `length`로 넘긴다. 길이가 `3`이면 유효한 인덱스는 `0`, `1`, `2`다. `length` 자체는 배열 끝 다음 위치를 가리키므로 읽어서는 안 된다.

## 실행 예제

길이와 세 번의 읽기 결과를 먼저 적어 보자. 실패한 읽기 뒤에도 결과 변수의 초기값 `-1`이 출력되는지 확인한다.

```c
--8<-- "examples/c/06.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/06.c -o "$lab_dir/arrays"
"$lab_dir/arrays"
```

```text
--8<-- "examples/c/expected/06.txt"
```

`read_at`는 `index >= length`에서 먼저 반환하므로 실패 시 배열을 읽거나 결과 객체를 쓰지 않는다. 반환값으로 성공을 판별한다. `-1`은 읽기 전 넣은 값이므로, 배열에 `-1`이 들어 있어도 읽기의 성공과 실패를 구별할 수 있다. 호출자가 실제 배열 또는 읽기 가능한 범위의 원소 수를 넘겨야 하고 `result`는 쓸 수 있는 `int` 객체의 주소여야 한다.

## 시스템 및 CPU 관점

배열 원소는 메모리에 연속한다. `values[index]`는 `*(values + index)`와 같고, 포인터 덧셈의 단위는 `int` 원소다. 컴파일러는 이에 해당하는 주소 계산을 생성한다. 런타임 길이는 배열 인덱스 식이 자동으로 확인하지 않으므로 프로그램의 조건 검사로 읽기 전에 경계를 확인한다.

`int grid[2][3]`처럼 배열의 원소가 배열이면 각 행의 원소와 행 자체가 각각 연속하며, 이 저장 순서와 순회 성능의 관계는 [19강 캐시와 지역성](cache-and-locality.md)에서 다룬다.

## 실습 및 해설

1. **배열을 한 칸 늘린다.** `cp examples/c/06.c "$lab_dir/arrays-lab.c"`로 복사하고 초기화 목록 뒤에 `40`을 넣는다. 위 명령에서 사본을 빌드·실행한다. 길이는 `4`, 마지막 유효 인덱스는 `3`, 마지막 값은 `40`이다. `index=4` 요청은 거절된다.
2. **길이가 0인 전달 범위를 확인한다.** 같은 사본에서 `return 0;` 앞에 `show_read(NULL, 0, 0);`을 추가한다. 추가 출력은 `index=0: rejected value=-1`이다. 길이 검사가 먼저 실패하므로 널 포인터 접근은 일어나지 않는다. 길이가 0일 때는 `length - 1`을 마지막 인덱스로 계산할 필요가 없다.

## 참고 자료

- [C17 투표 초안 N2176 §6.2.5, §6.3.1.1, §6.3.1.3, §6.3.2.1, §6.5.2.1, §6.5.3.4, §6.5.6, §6.7.6.3, §7.20.3](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 배열과 주소 계산

### 동작 모델

1. 배열을 선언한 곳에서 길이를 계산한다.
2. 호출에서 첫 원소의 주소와 읽을 수 있는 원소 수를 전달한다.
3. 함수는 인덱스가 길이 미만인지 확인하고 유효한 경로에서만 주소를 계산해 원소를 읽는다.

### 독립 컴파일러 실험

Linux GCC에서 경계 검사를 새니타이저와 함께 실행한다. 마지막 명령은 정상 출력이 기대와 같으면 아무것도 출력하지 않는다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -g -O2 \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/c/06.c -o "$lab_dir/arrays-sanitized"
"$lab_dir/arrays-sanitized" > "$lab_dir/arrays.txt"
diff -u examples/c/expected/06.txt "$lab_dir/arrays.txt"
```

### CPU 실행 및 성능 분석

4바이트 `int`를 사용하는 환경에서는 연속 원소 주소 사이의 간격이 4바이트다. C17이 보장하는 간격은 `sizeof(int)`다. 바이트 간격이나 현재 CPU 주소를 알 필요 없이 길이와 인덱스로 유효한 읽기를 결정할 수 있다.

### 난이도별 실습 및 해설

**배열 뒷부분만 넘긴다.** 원본의 새 사본에서 `main` 앞에 다음 함수를 추가한다. 길이가 양수면 첫 원소를 건너뛴 뒤 남은 범위에서 인덱스 0과 2를 요청한다.

```c
static void show_tail(const int *values, size_t length) {
    printf("tail from length=%zu\n", length);
    if (length > 0) {
        const int *tail = values + 1;
        const size_t tail_length = length - 1;
        show_read(tail, tail_length, 0);
        show_read(tail, tail_length, 2);
    }
}
```

`main`의 `return 0;` 앞에 다음 세 호출을 추가하고 사본을 빌드한다.

```c
    show_tail(NULL, 0);
    show_tail(values, 1);
    show_tail(values, length);
```

| 입력 길이 | 시작점과 남은 길이 | 읽기 결과 |
|---|---|---|
| 0 | 조건이 거짓이므로 주소와 길이를 계산하지 않는다. | `tail from length=0`만 출력 |
| 1 | 한 칸 뒤의 주소와 길이 0을 넘긴다. | 인덱스 0과 2 모두 `rejected value=-1` |
| 3 | 두 번째 원소의 주소와 길이 2를 넘긴다. | 인덱스 0은 `ok value=20`, 인덱스 2는 `rejected value=-1` |

길이 1의 실제 배열에서는 한 칸 뒤의 주소가 배열 끝 바로 다음 위치다. 이 주소를 만들 수는 있지만 역참조할 수 없다. `read_at`는 남은 길이가 0이면 모든 요청을 거절한다.

길이가 0일 때 `length - 1`의 결과를 `size_t`에 저장하면 `SIZE_MAX`가 되어 빈 범위를 매우 긴 범위로 잘못 전달할 수 있다. 뺄셈이 부호 없는 타입으로 수행되면 연산 자체가 모듈러 방식으로 최댓값을 만든다. `size_t`가 `int`로 정수 승격되는 구현에서는 뺄셈 결과가 `-1`이고, 이를 `size_t`로 변환할 때 `SIZE_MAX`가 된다. `NULL, 0`으로 빈 범위를 표현했다면 `NULL + 1`도 유효한 포인터 연산이 아니다. 따라서 `length > 0`을 확인한 경로에서만 두 식을 계산한다.

### 참고 자료

- [07강 포인터](pointers.md)에서 주소를 저장하는 포인터의 이동과 역참조를 더 자세히 살펴본다.
