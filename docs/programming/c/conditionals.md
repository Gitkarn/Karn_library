# 03. 조건문

## 학습 목표

- `switch`의 요청 분기와 `if`의 허용 조건이 각각 결정하는 것을 구분한다.
- `&&`와 `||`가 배열 검사 함수를 호출하는 경로를 실행 전에 예측한다.
- 범위 밖 인덱스가 배열 읽기에 전달되지 않는 이유를 출력에서 확인한다.

## 핵심 개념

`switch`는 정수 계열의 제어식을 평가해 일치하는 `case`의 문장부터 실행한다. 예제에서 `CANCEL`은 함수를 바로 끝낸다. `CHECK`와 `FORCE`는 같은 출력 문장으로 들어오고 `break`는 `switch`를 빠져나와 아래 `if`로 진행하게 한다.

`&&`는 왼쪽이 참일 때, `||`는 왼쪽이 거짓일 때만 오른쪽을 평가한다. 예제는 강제 요청이면 곧바로 허용한다. 일반 검사라면 인덱스가 `0` 이상이면서 원소 수보다 작을 때에만 `is_open`을 호출한다.

## 실행 예제

각 줄에서 `inspect=`가 나타날지 먼저 기록한다. `check slot=3`과 `force slot=3`은 같은 인덱스를 받는데, 왜 결과가 다를지도 생각해 보자.

```c
--8<-- "examples/c/03.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wswitch-enum examples/c/03.c -o "$lab_dir/conditions"
"$lab_dir/conditions"
```

```text
--8<-- "examples/c/expected/03.txt"
```

`inspect=`는 검사 함수에 들어갔다는 표시다. 음수와 배열 끝 다음 번호는 조건식에서 거절된다. `FORCE`는 검사 없이 허용하고 `CANCEL`은 허용 여부 자체를 계산하기 전에 돌아온다. 이 예제의 강제 허용은 결과 메시지만 출력하며, 범위 밖의 슬롯을 읽거나 쓰지 않는다.

## 시스템 및 CPU 관점

같은 C 조건식도 대상 CPU와 최적화에 따라 분기 명령이나 조건 선택 명령을 사용할 수 있다. 최적화 여부와 관계없이 예제의 `is_open` 호출에 따른 출력은 유지돼야 한다.

## 실습 및 해설

**인덱스 경계와 슬롯 상태를 따로 바꾼다.** `cp examples/c/03.c "$lab_dir/conditions-lab.c"`로 복사한다. 사본의 `show_request(CHECK, SLOT_COUNT);`를 `show_request(CHECK, SLOT_COUNT - 1);`로 바꾼다. 위 명령에서 소스 경로를 사본으로 바꾸어 실행한다. 해당 줄은 `check slot=2 inspect=2 -> allow`다. 이어 `slots`의 마지막 항목만 `false`로 바꾸면 `inspect=2`는 유지되고 결과는 `deny`로 바뀐다. 인덱스가 유효하다는 것과 슬롯이 열렸다는 것은 별도 조건이다.

## 참고 자료

- [C17 투표 초안 N2176 §6.5.13–§6.5.15, §6.8.4, §6.8.6.3](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 분기와 조건 선택

### 동작 모델

1. 요청 종류를 선택하고 취소라면 종료한다.
2. 강제 허용을 먼저 확인한다. 이때 `||`의 오른쪽은 평가하지 않는다.
3. 일반 검사에서 하한과 상한을 모두 통과해야 슬롯 상태를 읽는다.

### 독립 컴파일러 실험

부작용 없는 최댓값 선택 함수를 `"$lab_dir/max.c"`에 저장한다. `?:`의 두 값 중 어떤 값을 반환할지 설명하고, 호스트의 저최적화와 최적화 어셈블리를 각각 생성한다.

```c
int max2(int left, int right) {
    return left > right ? left : right;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -O0 -S "$lab_dir/max.c" -o "$lab_dir/max-O0.s"
cc -std=c17 -Wall -Wextra -Werror -pedantic -O2 -S "$lab_dir/max.c" -o "$lab_dir/max-O2.s"
```

### CPU 실행 및 성능 분석

AArch64에서는 비교한 뒤 `csel`로 두 레지스터 중 하나를 고를 수 있다. 다른 대상에서는 다른 명령을 사용할 수 있다. 이 실험의 두 후보는 이미 받은 정수 값이며, 실제 로그를 내는 검사 함수가 있는 본 예제와 구분해서 관찰한다.

### 난이도별 실습 및 해설

**강제 요청의 정책을 바꾼다.** 사본을 원본으로 되돌린다. 강제 요청도 인덱스가 유효해야 허용하되, 상태 검사는 일반 요청에만 하도록 `if` 조건을 바꾼다.

```c
    if (index >= 0 && index < SLOT_COUNT && (action == FORCE || is_open(slots, index))) {
```

같은 명령으로 빌드·실행한다. `force slot=3 -> deny`가 나오고 그 줄에는 `inspect=`가 없다. 강제 요청의 인덱스를 `0`으로 바꾸면 `force slot=0 -> allow`가 나오며 역시 검사 함수를 호출하지 않는다.

### 참고 자료

- [C17 투표 초안 N2176 §6.5.15, §6.8.4.1, §6.8.4.2](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
