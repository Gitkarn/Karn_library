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

## 실습 및 해설

1. **배열을 한 칸 늘린다.** `cp examples/c/06.c "$lab_dir/arrays-lab.c"`로 복사하고 초기화 목록 뒤에 `40`을 넣는다. 위 명령에서 사본을 빌드·실행한다. 길이는 `4`, 마지막 유효 인덱스는 `3`, 마지막 값은 `40`이다. `index=4` 요청은 거절된다.
2. **길이가 0인 전달 범위를 확인한다.** 같은 사본에서 `return 0;` 앞에 `show_read(NULL, 0, 0);`을 추가한다. 추가 출력은 `index=0: rejected value=-1`이다. 길이 검사가 먼저 실패하므로 널 포인터 접근은 일어나지 않는다. 길이가 0일 때는 `length - 1`을 마지막 인덱스로 계산할 필요가 없다.

## 참고 자료

- [C17 투표 초안 N2176 §6.2.5, §6.3.2.1, §6.5.2.1, §6.5.3.4, §6.5.6, §6.7.6.3](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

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

**배열 뒷부분만 넘긴다.** 사본을 원본으로 되돌린 뒤 `return 0;` 앞에 다음을 추가한다. 첫 번째 요청이 원래 배열의 어느 원소에 해당하는지 예측하고 실행한다.

```c
    show_read(values + 1, length - 1, 0);
    show_read(values + 1, length - 1, 2);
```

추가 출력은 `index=0: ok value=20`과 `index=2: rejected value=-1`이다. 포인터가 원래 배열의 두 번째 원소부터 가리키므로 새 범위의 인덱스는 거기서 `0`부터 시작한다. 시작점을 한 칸 옮기면서 읽어도 되는 개수도 하나 줄였다.

### 참고 자료

- [07강 포인터](pointers.md)에서 주소를 저장하는 포인터의 이동과 역참조를 더 자세히 살펴본다.
