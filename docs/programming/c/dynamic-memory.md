# 12. 동적 메모리

## 학습 목표

- 원소 개수를 바이트 크기로 바꾸기 전에 `size_t` 범위를 검사한다.
- `calloc` 직후, `realloc` 실패 후, `realloc` 성공 후에 읽을 수 있는 원소를 예측한다.
- 동적 배열에서 현재 길이와 용량을 구분하고, 공간 확보에 성공한 뒤에만 길이를 늘린다.

## 핵심 개념

`calloc(count, sizeof *items)`는 원소 `count`개에 해당하는 공간을 확보하고 모든 비트를 0으로 초기화한다. 예제의 `Point`에는 `int` 멤버만 있으므로 두 좌표를 `0`으로 읽을 수 있다. 포인터의 널 값이나 부동소수점 `0.0`까지 같은 비트 표현이라고 가정하면 안 된다.

두 할당 경로에서 `count == 0`과 `count > SIZE_MAX / sizeof *items`를 먼저 검사한다. `calloc`은 개수와 원소 크기를 따로 받지만 이 검사를 거치면 표현할 수 없는 요청을 할당기 호출 전에 거절할 수 있다. `realloc`에 넘길 `count * sizeof *items`도 검사 뒤에 계산한다. 배열을 비울 때는 용량 `0`으로 재할당하는 대신 `free`로 해제한다.

양수 크기의 `realloc`이 실패하면 원래 할당 객체와 내용은 유지된다. 따라서 임시 포인터로 반환값을 받은 뒤 성공했을 때만 소유 포인터와 용량을 갱신한다. 성공하면 새 객체의 앞부분에 기존 내용이 보존되고, 늘어난 영역은 값을 써 넣은 뒤에 읽는다. 성공 전에 보관한 원래 포인터나 원소의 주소는 성공 후에 사용하지 않는다.

## 실행 예제

아래 프로그램은 `(7,9)`를 저장한 뒤 한 번은 확장을 거절하고, 그 다음에는 실제로 확장한다. 거절된 요청 전후에 첫 원소와 용량이 어떻게 되는지, 새로 쓴 좌표가 어느 줄에 나오는지 예측해 보자.

```c
--8<-- "examples/c/12.c"
```

저장소 루트에서 컴파일하고 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/12.c -o "$lab_dir/points"
"$lab_dir/points"
```

예상 출력

```text
--8<-- "examples/c/expected/12.txt"
```

- `Point`에는 두 `int` 멤버가 있으므로 `sizeof(Point)`는 최소 2다. 따라서 `SIZE_MAX`개 요청은 두 진입점에서 모두 할당 전에 거절된다. 실제 메모리 부족을 일으킬 필요가 없다.
- `reserve`의 `resize` 함수 포인터는 할당 실패를 재현하기 위한 매개변수다. 정상 경로에는 `realloc`을 넘기고, 실패를 확인하는 경로에는 `reject_resize`를 넘긴다. `reject_resize`는 양수 크기의 재할당에 실패한 상황을 재현한다. 원래 객체를 건드리지 않고 `NULL`을 반환하므로 포인터와 용량 `2`가 유지되고, 첫 좌표는 계속 `(7,9)`다.
- 다음 `reserve`는 실제 `realloc`으로 용량을 `4`로 늘린다. 첫 좌표를 읽을 수 있고, 인덱스 `2`에는 `(11,13)`을 먼저 저장한 뒤 읽는다. 초기 할당에 성공한 뒤에는 이후 확장에 실패하더라도 `main`이 마지막으로 소유한 객체를 `free`한다.

## 시스템 및 CPU 관점

할당기는 제자리에서 공간을 늘리거나 내용을 다른 위치로 옮길 수 있다. 예제는 주소의 변화, 할당기 내부 동작, 실행 시간을 출력하지 않는다. 두 경우 모두 보존된 값과 성공 후 갱신한 용량으로 결과를 확인한다.

## 실습 및 해설

1. **크기 0을 입구에서 거절하기.** `cp examples/c/12.c "$lab_dir/points.c"`로 사본을 만든다. `start_array(&array, SIZE_MAX)`와 `reserve(array, SIZE_MAX, realloc)`의 `SIZE_MAX`를 각각 `0`으로 바꾸고, 해당하는 두 출력의 `oversized`를 `zero`로 바꾼다. 위 빌드 명령에서 소스 경로만 `"$lab_dir/points.c"`로 바꿔 실행한다. 첫 시작 요청과 확장 요청이 각각 거절되고, 두 줄의 `zero` 표시 외에는 원본과 같은 결과가 나온다.
2. **실패 경로와 이미 충분한 용량 비교하기.** 사본을 원본으로 되돌리고 `reserve(array, 4, reject_resize)`의 `4`를 `2`로 바꾼다. 감싸고 있는 `if`의 첫 조건을 `!reserve(array, 2, reject_resize)`로 바꾸고 출력의 `resize failure`를 `already sufficient`로 바꾼 후 다시 실행한다. 기존 포인터와 용량이 유지된다. `reserve`는 이미 용량이 충분하면 성공을 반환하고 `reject_resize`를 호출하지 않는다. 그 다음 실제 확장은 이전과 동일하게 성공한다.

## 참고 자료

- [C17 투표 초안 N2176 §6.2.5, §7.20.3, §7.22.3–§7.22.3.5](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [WG14 DR 400 — 크기 0인 재할당](https://www.open-std.org/jtc1/sc22/wg14/issues/c11c17/issue0400.html)
- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 동적 메모리와 할당기

### 동작 모델

1. 요청 개수를 검사한다. 늘릴 필요가 없으면 현재 상태 그대로 성공한다.
2. 늘려야 하면 바이트 크기를 계산하고 임시 포인터에 재할당 결과를 받는다.
3. 실패하면 기존 상태로 반환한다. 성공하면 소유 포인터와 용량을 갱신한 뒤 새 원소를 저장할 수 있다.

### 독립 컴파일러 실험

Linux의 GCC 환경에서 실패 재현 경로가 포함된 원본을 엄격 경고와 AddressSanitizer·UndefinedBehaviorSanitizer로 검사한다. 마지막 명령은 정상 출력이 기대출력과 같으면 아무것도 출력하지 않는다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -g \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/c/12.c -o "$lab_dir/points-sanitized"
"$lab_dir/points-sanitized" > "$lab_dir/points.txt"
diff -u examples/c/expected/12.txt "$lab_dir/points.txt"
```

### CPU 실행 및 성능 분석

배열이 가득 찬 상태에서 새 원소를 추가할 때마다 용량을 두 배로 늘리면, 필요한 만큼 한 칸씩 늘릴 때보다 재할당 호출 수가 준다. 그 대신 한동안 쓰지 않는 용량을 보유한다. C17의 `realloc` 규칙으로는 각 호출에서 데이터가 이동하는지나 그 비용을 알 수 없다.

### 난이도별 실습 및 해설

**고급. `append`로 확장 실패 뒤 같은 원소를 다시 추가하기.** 원본을 `"$lab_dir/append.c"`에 복사한다. `demonstrate_growth`부터 파일 끝까지를 아래 코드로 교체한다. `start_array`, `reserve`, `reject_resize`는 그대로 사용한다. 확장 실패 직후와 재시도 직후의 길이와 용량, 두 번의 호출 중 세 번째 원소가 기록되는 시점을 예측해 보자.

```c
static bool append(PointArray *array, size_t *length, Point point,
                   void *(*resize)(void *, size_t)) {
    if (*length == array->capacity) {
        if (array->capacity > SIZE_MAX / 2 ||
            !reserve(array, array->capacity * 2, resize)) {
            return false;
        }
    }

    array->items[*length] = point;
    ++*length;
    return true;
}

int main(void) {
    PointArray array = {0};
    size_t length = 0;
    if (!start_array(&array, 2)) {
        return EXIT_FAILURE;
    }

    Point third = {5, 6};
    if (!append(&array, &length, (Point){1, 2}, realloc) ||
        !append(&array, &length, (Point){3, 4}, realloc) ||
        append(&array, &length, third, reject_resize)) {
        free(array.items);
        return EXIT_FAILURE;
    }
    printf("after failure: length=%zu capacity=%zu\n", length, array.capacity);

    if (!append(&array, &length, third, realloc)) {
        free(array.items);
        return EXIT_FAILURE;
    }
    printf("after retry: length=%zu capacity=%zu\n", length, array.capacity);
    for (size_t i = 0; i < length; ++i) {
        printf("(%d,%d)\n", array.items[i].x, array.items[i].y);
    }
    free(array.items);
    return EXIT_SUCCESS;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic "$lab_dir/append.c" -o "$lab_dir/append"
"$lab_dir/append"
```

```text
after failure: length=2 capacity=2
after retry: length=3 capacity=4
(1,2)
(3,4)
(5,6)
```

`append`는 양수 용량으로 초기화한 배열과 `length <= capacity`를 전제로 한다. `SIZE_MAX / 2`를 이용해 원소 개수 배가를 검사한 후, `reserve`가 바이트 크기를 별도로 검사한다. 가득 찬 배열을 늘리지 못하면 새 원소를 저장하기 전에 반환한다. 재시도에 성공할 때만 세 번째 원소가 저장되고 길이가 `3`이 된다.

이 예제처럼 호출할 함수를 인수로 넘기는 방법은 [13. 함수 포인터](function-pointers.md)에서 이어서 다룬다.

### 참고 자료

- [C17 투표 초안 N2176 §7.22.3.2, §7.22.3.3, §7.22.3.5](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
