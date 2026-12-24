# 04. 반복문

## 학습 목표

- 반복문의 초기화, 조건, 본체, 갱신, 종료 위치를 추적한다.
- 처리한 원소 수와 현재까지의 합을 기준으로 반복문의 정확성을 설명한다.
- 누산기 두 개로 합을 계산하고 짝수 길이, 홀수 길이, 빈 입력에서 결과를 확인한다.

## 핵심 개념

[03강 조건문](conditionals.md)에서 조건에 따라 두 경로를 나눴다. 반복문에서는 조건이 참인 동안 본체로 돌아간다. `for`와 `while`은 본체 전에 조건을 검사한다. `do … while`은 본체를 먼저 실행하므로 조건이 처음부터 거짓이어도 본체는 한 번 실행된다.

`sum_one`의 반복 조건을 검사하는 시점에 `i`는 이미 더한 원소 수다. `sum`에는 처음 `i`개 원소의 합이 들어 있다. 한 원소를 더하고 `i`를 하나 늘리면 다음 검사에서도 그 관계가 성립한다. 이런 성질을 **루프 불변식**이라고 한다.

## 실행 예제

`2, 4, 6, 8, 10` 중 첫 네 개를 사용할 때와 다섯 개를 사용할 때의 합을 먼저 적어 보자. 원소 수가 `0`인 호출에서 어느 배열 읽기가 일어나는지도 예측한다.

```c
--8<-- "examples/c/04.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/04.c -o "$lab_dir/loops"
"$lab_dir/loops"
```

```text
--8<-- "examples/c/expected/04.txt"
```

단일 누산기와 두 누산기의 결과는 각각 짝수 길이에서 `20`, 홀수 길이에서 `30`이다. `NULL, 0`을 넘기면 반복 조건과 남은 원소 조건이 모두 거짓으로 끝나므로 널 포인터를 역참조하지 않는다. 길이가 양수인 경우 호출자가 그 수만큼 읽을 수 있는 원소를 제공해야 한다.

## 시스템 및 CPU 관점

누산기 하나를 사용하는 루프는 다음 덧셈에서 직전 합이 필요하다. 두 누산기로 분리하면 쌍의 각 원소를 다른 합에 더할 수 있다. 예제가 확인하는 것은 결과의 일치다. 두 누산기의 실제 성능은 대상과 컴파일 결과에 달려 있다.

## 실습 및 해설

**길이가 하나인 입력을 추가한다.** `cp examples/c/04.c "$lab_dir/loops-lab.c"`로 복사한다. 사본에서 `compare(NULL, 0);` 앞에 `compare(values, 1);`을 추가한다. 새 줄의 결과를 예측하고 위 빌드 명령에서 사본을 컴파일한다.

추가 출력은 `length=1 one=2 two=2`다. `sum_two`는 두 원소를 묶는 반복문을 건너뛰고, 남은 첫 원소를 `if`에서 한 번 더한다. 빈 입력에서는 이 `if`도 건너뛴다.

## 참고 자료

- [C17 투표 초안 N2176 §6.2.5, §6.8.5.1–§6.8.5.3](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 루프와 의존성

### 동작 모델

```mermaid
flowchart LR
    N0["초기화"] --> N1{"조건 검사"}
    N1 -->|참| N2["본체"]
    N2 --> N3["갱신"]
    N3 --> N1
    N1 -->|거짓| N4["종료 후 다음 문장"]
```

### 독립 컴파일러 실험

최적화 수준이 달라도 원본의 경계 입력 결과가 같은지 확인한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -O0 examples/c/04.c -o "$lab_dir/loops-O0"
cc -std=c17 -Wall -Wextra -Werror -pedantic -O2 examples/c/04.c -o "$lab_dir/loops-O2"
"$lab_dir/loops-O0" > "$lab_dir/loops-O0.txt"
"$lab_dir/loops-O2" > "$lab_dir/loops-O2.txt"
diff -u examples/c/expected/04.txt "$lab_dir/loops-O0.txt"
diff -u "$lab_dir/loops-O0.txt" "$lab_dir/loops-O2.txt"
```

### CPU 실행 및 성능 분석

`unsigned` 덧셈은 해당 타입의 범위에서 모듈러 연산이므로 더하는 순서를 바꾸거나 합을 둘로 나눠도 최종 값은 같다. 여기에서 쓴 작은 값은 표현 범위를 넘지 않는다. 일반적인 합이 타입의 범위를 넘을 수 있다면 필요한 결과 타입을 따로 정한다.

### 난이도별 실습 및 해설

**두 누산기의 중간값으로 홀수 꼬리를 찾는다.** 실행 가능한 답안은 위 예제의 `sum_two`다. 원본 사본의 `return first + second;` 직전에 아래 한 줄을 넣는다. 짝수, 홀수, 빈 입력 순으로 중간값을 적고 실행한다.

```c
    printf("parts: %u %u\n", first, second);
```

중간값은 차례로 `parts: 8 12`, `parts: 18 12`, `parts: 0 0`이다. 한 쌍을 처리할 때마다 `i`는 2씩 늘며 `i <= length`가 유지된다. 그래서 `length - i >= 2`가 참이면 `i`와 `i + 1`이 둘 다 유효하다. 다섯 번째 `10`은 첫 누산기에만 추가된다.

### 참고 자료

- [05강 함수](functions.md)에서 예제처럼 계산 부분을 함수로 나누고 결과를 반환하는 방법을 이어서 살펴본다.
