# 16. 정렬과 패딩

## 학습 목표

- 정렬 요구, 멤버 오프셋, 구조체 전체 크기를 각각 구한다.
- 첫 멤버와 배열 간격 같은 레이아웃의 관계를 환경에 고정되지 않는 검사로 확인한다.
- 패딩을 비교하지 않고 멤버 값을 비교한다.

## 핵심 개념

[09강 구조체](structs.md)에서 멤버 사이와 끝에 틈이 생길 수 있음을 봤다. 정렬은 해당 타입의 객체를 놓을 주소에 대한 요구다. 패딩은 정렬 등에 맞추려고 구현이 삽입할 수 있는 바이트다. [15강 비트 연산](bit-operations.md)이 값 안의 비트 위치를 다뤘다면, 여기서는 객체 안에서 멤버가 놓인 바이트 위치를 다룬다.

| 식 | 알려 주는 값 |
|---|---|
| `_Alignof(struct Item)` | 구조체 타입의 정렬 요구 |
| `offsetof(struct Item, count)` | 구조체 시작부터 `count`까지의 바이트 수 |
| `sizeof(struct Item)` | 끝 패딩까지 포함한 구조체 크기 |

첫 멤버 앞에는 패딩이 없다. 연속된 구조체 배열에서 두 원소 시작점의 간격은 `sizeof(struct Item)`이고, 두 원소 모두 정렬 요구를 충족한다. 크기와 정렬의 수치 자체는 구현마다 달라질 수 있다.

## 실행 예제

두 객체가 같은 멤버 값으로 시작한다. `second.count`만 바꾼 후 어떤 줄의 결과가 `0`으로 바뀔지 예상한다.

```c
--8<-- "examples/c/16.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/16.c -o "$lab_dir/layout"
"$lab_dir/layout"
```

예상 출력

```text
--8<-- "examples/c/expected/16.txt"
```

앞 두 줄은 특정 크기를 출력하는 대신 오프셋과 정렬 관계를 확인한다. `same_value`는 멤버 값만 읽는다. 구조체의 객체 표현에는 값이 지정되지 않은 패딩 바이트가 있을 수 있으므로 `memcmp`의 결과를 일반적인 구조체 값 비교로 사용하지 않는다.

## 시스템 및 CPU 관점

기계 명령이 비정렬 접근을 지원하는 경우에도 C 포인터를 만들 때 대상 타입의 정렬 요구를 지켜야 한다. 레이아웃은 표준 질의 연산으로 관찰할 수 있다.

외부 버퍼에서 `unsigned`를 읽으려면 원본에 읽을 수 있는 바이트가 `sizeof(unsigned)`개 이상 있어야 한다. 그 바이트가 대상 타입에서 유효한 표현이라는 전제 아래, `unsigned value;`로 선언한 정렬된 변수에 `memcpy(&value, bytes, sizeof value);`로 복사할 수 있다. `memcpy`는 바이트 순서를 그대로 보존하므로 데이터 형식과 호스트의 바이트 순서가 다르면 형식에 맞춰 변환한 뒤 값으로 사용한다. 외부 형식의 필드 폭이나 표현이 호스트 타입과 다르면 형식이 지정한 바이트를 읽어 값을 조립한다. `memcpy` 선언은 `<string.h>`에서 가져온다.

## 실습 및 해설

1. **다른 멤버만 바꾼다.** `cp examples/c/16.c "$lab_dir/layout-lab.c"`로 복사한다. 사본의 `second.count = 13u;`를 `second.code = 8;`로 바꾼다. 마지막 출력의 이름도 `after code change`로 바꾼 뒤 이전 명령의 소스 경로를 사본으로 바꾸고 실행한다. 두 멤버 중 하나가 다르면 마지막 줄의 결과는 `0`이다.
2. **변경과 복원을 구분한다.** 같은 사본에서 마지막 비교 뒤 `second.code = first.code;`를 추가한다. 이어 `printf("restored: %d\n", same_value(&first, &second));`를 추가하고 실행한다. 추가 출력 `restored: 1`은 값이 다시 같아졌다는 뜻이다. 이 결과를 위해 구조체의 모든 바이트를 초기화할 필요는 없다.

## 참고 자료

- [C17 투표 초안 N2176 §6.2.6.1, §6.2.8, §6.3.2.3, §6.5.3.4, §6.7.2.1, §7.19, §7.24.2.1](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 정렬과 패딩

### 동작 모델

1. 멤버가 요구하는 정렬에 맞춰 오프셋을 정한다.
2. 마지막 멤버 뒤에서 구조체 배열의 다음 원소도 정렬될 수 있도록 필요한 공간을 둔다.
3. 구조체 값은 멤버를 통해 비교하고, 레이아웃은 타입 질의로 따로 관찰한다.

### 독립 컴파일러 실험

Linux GCC에서 일정한 값을 확인하는 예제를 새니타이저로 다시 실행한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -g -O2 \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/c/16.c -o "$lab_dir/layout-sanitized"
"$lab_dir/layout-sanitized" > "$lab_dir/layout.txt"
diff -u examples/c/expected/16.txt "$lab_dir/layout.txt"
```

### CPU 실행 및 성능 분석

정렬과 패딩은 구조체 배열의 메모리 배치에 영향을 준다. 멤버를 재배치하면 배열 원소의 간격이 달라질 수 있다. 간격만으로 실제 비용을 단정할 수 없으므로 아래에서는 바이트 수만 관찰한다.

### 난이도별 실습 및 해설

**멤버 순서를 바꾸고 패딩의 위치를 비교한다.** 원본을 `"$lab_dir/layout-order.c"`로 복사한다. 기존 `struct Item`과 비교 코드를 보존하고, `main` 바로 앞에 다음 코드 전체를 추가한다.

```c
struct ReversedItem {
    unsigned count;
    unsigned char code;
};

static void print_layout(void) {
    size_t count_offset = offsetof(struct Item, count);
    size_t item_middle = count_offset - sizeof((struct Item){0}.code);
    size_t item_tail = sizeof(struct Item) -
                       (count_offset + sizeof((struct Item){0}.count));

    size_t code_offset = offsetof(struct ReversedItem, code);
    size_t reversed_middle = code_offset - sizeof((struct ReversedItem){0}.count);
    size_t reversed_tail = sizeof(struct ReversedItem) -
                           (code_offset + sizeof((struct ReversedItem){0}.code));

    printf("Item: alignment=%zu middle=%zu tail=%zu size=%zu\n",
           _Alignof(struct Item), item_middle, item_tail, sizeof(struct Item));
    printf("ReversedItem: alignment=%zu middle=%zu tail=%zu size=%zu\n",
           _Alignof(struct ReversedItem), reversed_middle, reversed_tail,
           sizeof(struct ReversedItem));
}
```

`main`의 `return 0;` 앞에 `print_layout();`을 추가한다. 위 실행 예제와 같은 플래그로 사본을 컴파일하고 실행한다. 두 줄이 기존 출력에 추가된다.

```text
Item: alignment=4 middle=3 tail=0 size=8
ReversedItem: alignment=4 middle=0 tail=3 size=8
```

x86-64 Linux GCC에서는 `code`가 1바이트, `count`가 4바이트다. `Item`의 두 번째 멤버인 `count`는 오프셋 4에서 시작하므로 중간 패딩은 `4 - 1 = 3`, 끝 패딩은 `8 - (4 + 4) = 0`이다. `ReversedItem`의 두 번째 멤버인 `code`도 오프셋 4에서 시작한다. 이 경우 중간 패딩은 `4 - 4 = 0`, 끝 패딩은 `8 - (4 + 1) = 3`이다. 여기서 `sizeof`의 피연산자는 평가되지 않는다. 타입의 크기와 정렬, 멤버 배치는 구현에 따라 달라질 수 있으므로 다른 환경에서는 수치를 다시 구한다.

### 참고 자료

- [C17 투표 초안 N2176 §6.2.5, §6.7.2.1, §7.19](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [17강 컴파일과 링킹](compilation-and-linking.md)에서 함수 선언을 여러 소스가 같은 헤더로 공유하는 이유를 이어서 살펴본다.
