# 09. 구조체

## 학습 목표

- 서로 다른 타입의 값을 구조체 한 객체로 묶고 멤버 이름으로 초기화한다.
- 구조체 복사와 포인터를 통한 멤버 갱신을 실행 결과로 구분한다.
- `offsetof`와 `sizeof`의 관찰값에서 멤버 순서와 패딩을 설명한다.

## 핵심 개념

[08강 문자열](strings.md)의 문자열 주소와 재고 수량, 수량 한도를 한 레코드로 묶는다. `struct Stock`은 멤버 타입을 정한다. `{.name = "bolts", .count = 2u, .limit = 3u}`처럼 멤버 이름을 지정하면 어느 값이 어느 멤버로 들어가는지 드러난다.

`copy.name`에서 `.`은 구조체 객체의 멤버를 지정한다. `stock->count`의 `->`는 포인터를 따라가서 그 구조체의 멤버를 지정한다. `struct Stock copy = original;`은 구조체 값을 복사한다. 주소를 담은 `name`도 주소 값이 복사된다. 복사 직후 두 포인터는 같은 문자열을 가리킨다. 그 뒤 `copy.name = "spare";`는 복사본이 가리키는 대상을 바꾼다. 포인터가 수정 가능한 버퍼를 가리키는 경우에는 한 포인터로 그 버퍼를 수정하면 다른 포인터를 통해서도 바뀐 내용을 읽게 된다. 예제의 문자열 리터럴은 수정할 수 없다.

멤버 선언이 `char name[8];`인 구조체라면 구조체 초기화 복사나 대입으로 배열의 원소도 복사된다. 각 구조체에 별도의 배열이 있으므로 복사본의 `name[0]`을 바꿔도 원본 배열의 첫 문자는 그대로다. 구조체 단위의 복사와 멤버 배열에 직접 대입하는 문법을 구분한다. 배열 멤버를 새 문자열로 채우려면 범위를 확인해 원소를 쓴다.

## 실행 예제

원본과 복사본의 재고가 모두 `2`에서 시작한다. 복사본에 물건을 두 번 추가하면 각 호출이 성공할지, 원본과 복사본의 최종 값은 무엇일지 예측한다.

```c
--8<-- "examples/c/09.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/09.c -o "$lab_dir/structs"
"$lab_dir/structs"
```

예상 출력

```text
--8<-- "examples/c/expected/09.txt"
```

첫 호출은 복사본을 한도 `3`까지 늘리고 두 번째 호출은 거절된다. `add_one`은 `&copy`로 찾아간 객체에만 쓴다. 한도보다 작은 경우에만 증가시키므로 `unsigned`의 표현 범위도 넘지 않는다.

## 시스템 및 CPU 관점

비트 필드가 아닌 구조체 멤버는 선언 순서대로 높은 주소에 놓인다. 정렬 요구에 따라 멤버 사이와 끝에 패딩이 들어갈 수 있다. 대표 예제는 멤버 값을 출력하므로 주소, 오프셋, 구조체 크기가 달라도 같은 기대출력을 쓸 수 있다.

## 실습 및 해설

1. **처음부터 한도에 도달한 상태를 만든다.** `cp examples/c/09.c "$lab_dir/structs-lab.c"`로 복사하고 `original`의 `.limit = 3u`를 `.limit = 2u`로 바꾼다. 두 호출의 결과를 적은 뒤 위 명령의 소스 경로를 사본으로 바꾸어 빌드·실행한다. 둘 다 `full`이고 두 레코드의 수량은 `2`다.
2. **갱신할 객체를 바꾼다.** 사본을 원본으로 되돌린다. 첫 번째 호출만 `add_one(&original)`로 바꾸고 각각의 최종 수량을 예측한 뒤 실행한다. 두 호출 모두 `ok`이고 두 레코드가 각각 `3`에 도달한다.

## 참고 자료

- [C17 투표 초안 N2176 §6.5.2.3, §6.5.16.1, §6.7.2.1, §6.7.9](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 구조체와 ABI 배치

### 동작 모델

1. 선언 순서대로 멤버들을 놓는다.
2. 다음 멤버에 필요한 정렬에 맞추느라 중간에 패딩을 둘 수 있다.
3. 구조체 전체의 크기는 마지막 멤버 뒤의 패딩도 포함한다. 구조체 배열에서는 이 크기만큼 이동해 다음 원소에 닿으므로, 끝 패딩은 다음 원소와 그 멤버의 정렬을 유지하는 데 쓰인다.

### 독립 컴파일러 실험

아래 코드를 `"$lab_dir/layout.c"`로 저장한다. `offsetof`는 구조체 시작에서 해당 멤버까지의 바이트 수를 반환한다. `_Alignof`로 타입의 정렬 요구를, `sizeof`로 패딩을 포함한 크기를 확인한다.

```c
#include <stddef.h>
#include <stdio.h>

struct Layout {
    char code;
    int count;
    char flag;
};

int main(void) {
    printf("int: size=%zu align=%zu\n", sizeof(int), _Alignof(int));
    printf("layout: code=%zu count=%zu flag=%zu size=%zu align=%zu\n",
           offsetof(struct Layout, code), offsetof(struct Layout, count),
           offsetof(struct Layout, flag), sizeof(struct Layout),
           _Alignof(struct Layout));
    return 0;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic "$lab_dir/layout.c" -o "$lab_dir/layout"
"$lab_dir/layout"
```

### CPU 실행 및 성능 분석

첫 멤버 `code` 앞에는 패딩이 없어 오프셋이 `0`이다. `count`와 `flag`의 오프셋 및 전체 크기는 환경에서 관찰한다. 예를 들어 `count`의 오프셋이 `4`라면, 첫 바이트 뒤 세 바이트가 `count` 앞의 간격에 해당한다. 구조체 전체의 바이트를 복사하는 방식으로 다른 시스템에서 읽을 파일 형식을 정의하려면 레이아웃과 바이트 순서 문제를 별도로 해결해야 한다.

### 난이도별 실습 및 해설

**멤버 순서와 패딩을 비교한다.** 위 파일에서 `struct Layout`의 멤버 선언을 `int count; char code; char flag;` 순서로만 바꾸고 같은 명령으로 빌드·실행한다.

두 실행의 `size`와 각 오프셋을 비교해 중간과 끝의 패딩을 계산한다. x86-64 Linux GCC의 기본 배치에서 얻는 예시 답은 다음과 같다.

| 선언 순서 | `offsetof` 관찰값 | 중간 패딩 | 끝 패딩 | `sizeof(struct Layout)` |
|---|---|---:|---:|---:|
| `char, int, char` | `code=0 count=4 flag=8` | 3 | 3 | 12 |
| `int, char, char` | `code=4 count=0 flag=5` | 0 | 2 | 8 |

두 실행 모두 `sizeof(int) == 4`, `_Alignof(int) == 4`, `_Alignof(struct Layout) == 4`다. 첫 배치에서 `code`가 차지하는 1바이트가 끝난 뒤 `count`의 오프셋 4까지 3바이트가 비어 있다. `flag` 다음 오프셋은 9이고 전체 크기는 12이므로 끝에 3바이트가 있다. 두 번째 배치에서는 세 멤버가 연달아 놓이고 `flag` 다음 오프셋 6부터 크기 8까지 2바이트가 남는다.

`struct Layout rows[2]`의 두 번째 원소는 첫 원소에서 정확히 `sizeof(struct Layout)`바이트 뒤에 있다. 관찰한 간격 12와 8은 모두 정렬 요구 4의 배수다. 각 원소의 `count` 오프셋도 4의 배수이므로 연속된 원소에서도 `int`의 정렬이 유지된다. C17은 배열 원소가 연속이라는 점과 구조체의 첫 멤버 앞에 패딩이 없다는 점을 보장한다. 표의 크기, 정렬, 오프셋과 패딩 수치는 이 ABI와 컴파일러 설정의 관찰값이다. 다른 대상이나 배치 옵션에서는 같은 코드로 다시 측정한다.

### 참고 자료

- [C17 투표 초안 N2176 §6.2.5, §6.2.8, §6.5.3.4, §6.7.2.1, §7.19](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [10강 공용체와 열거형](unions-and-enums.md)에서 한 저장 공간을 공유하는 멤버와 종류를 표시하는 태그를 살펴본다.
