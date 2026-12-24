# 09. 구조체

## 학습 목표

- 서로 다른 타입의 값을 구조체 한 객체로 묶고 멤버 이름으로 초기화한다.
- 구조체 복사와 포인터를 통한 멤버 갱신을 실행 결과로 구분한다.
- `offsetof`와 `sizeof`의 관찰값에서 멤버 순서와 패딩을 설명한다.

## 핵심 개념

[08강 문자열](strings.md)의 문자열 주소와 재고 수량, 수량 한도를 한 레코드로 묶는다. `struct Stock`은 멤버 타입을 정한다. `{.name = "bolts", .count = 2u, .limit = 3u}`처럼 멤버 이름을 지정하면 어느 값이 어느 멤버로 들어가는지 드러난다.

`copy.name`에서 `.`은 구조체 객체의 멤버를 지정한다. `stock->count`의 `->`는 포인터를 따라가서 그 구조체의 멤버를 지정한다. `struct Stock copy = original;`은 구조체 값을 복사한다. 주소를 담은 `name`도 주소 값이 복사된다. 이 예에서 문자열 내용은 그대로이고, `copy.name`에 새 리터럴의 주소를 넣어 복사본의 이름을 바꾼다.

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

- [C17 투표 초안 N2176 §6.5.2.3, §6.7.2.1, §6.7.9](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 구조체와 ABI 배치

### 동작 모델

1. 선언 순서대로 멤버들을 놓는다.
2. 다음 멤버에 필요한 정렬에 맞추느라 중간에 패딩을 둘 수 있다.
3. 구조체 전체의 크기는 마지막 멤버 뒤의 패딩도 포함한다.

### 독립 컴파일러 실험

아래 코드를 `"$lab_dir/layout.c"`로 저장한다. `offsetof`는 구조체 시작에서 해당 멤버까지의 바이트 수를 반환한다.

```c
#include <stddef.h>
#include <stdio.h>

struct Layout {
    char code;
    int count;
    char flag;
};

int main(void) {
    printf("code=%zu count=%zu flag=%zu size=%zu\n",
           offsetof(struct Layout, code), offsetof(struct Layout, count),
           offsetof(struct Layout, flag), sizeof(struct Layout));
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

이제 첫 멤버가 `count`이므로 `count=0`이다. `code`와 `flag`도 새 선언 순서로 놓인다. 두 실행의 `size`를 비교해 중간과 끝의 패딩이 어떻게 달라질 수 있는지 설명한다. 크기가 달라지는 정도는 구현이 정한다.

### 참고 자료

- [C17 투표 초안 N2176 §6.7.2.1, §7.19](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [10강 공용체와 열거형](unions-and-enums.md)에서 한 저장 공간을 공유하는 멤버와 종류를 표시하는 태그를 살펴본다.
