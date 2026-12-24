# 19. 캐시와 지역성

## 학습 목표

- C의 2차원 배열을 행 배열들의 배열로 보고 원소의 바이트 오프셋을 계산한다.
- 행 우선과 열 우선의 접근 순서와 합을 비교한다.
- 모형의 캐시 라인 전환 수와 실제 캐시 미스·실행 시간의 차이를 설명한다.

## 핵심 개념

C의 `matrix[3][4]`에서 각 행에는 원소 네 개가 연속한다. 행과 열 번호가 각각 `row`와 `col`이면 배열 시작에서 원소까지의 오프셋은 `(row * 4 + col) * sizeof matrix[0][0]`이다.

캐시 라인은 CPU 캐시가 데이터를 담는 단위다. 한 번 읽은 위치 근처를 이어서 접근하면 같은 라인에 이미 들어 있는 데이터를 다시 사용할 기회가 생긴다. 예제는 오프셋 0에서 시작하는 **4바이트 라인 모형**을 사용한다. `offset / 4`를 모형 라인 번호로 정하고, 직전 접근과 번호가 달라질 때 전환을 센다.

## 실행 예제

행 우선 첫 네 오프셋과 열 우선 첫 네 오프셋을 적는다. 두 방식이 모든 원소를 한 번씩 방문하는지, 그때의 합이 같은지도 예측하자.

```c
--8<-- "examples/c/19.c"
```

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/19.c -o "$lab_dir/locality"
"$lab_dir/locality"
```

```text
--8<-- "examples/c/expected/19.txt"
```

`offset[L번호]`는 배열 안의 오프셋과 모형 라인 번호를 나타낸다. 두 순회가 `1`부터 `12`까지 모두 더하므로 합은 `78`이다. 행 우선은 각 라인을 한 번씩 이어서 읽어 두 번 전환한다. 열 우선은 매 접근마다 라인이 바뀌어 열한 번 전환한다.

## 시스템 및 CPU 관점

모형에서 같은 세 라인을 방문하고도 전환 횟수가 다를 수 있다. 전환 자체는 캐시에서 이미 보관하는 라인을 다시 선택하는 상황도 포함한다. 실제 캐시 미스를 알려면 배열 시작 주소, CPU의 라인 크기, 아직 캐시에 남아 있는 데이터와 교체 동작 등을 고려해야 한다.

## 실습 및 해설

**라인 크기가 바뀔 때 오프셋과 라인 번호를 비교한다.** `cp examples/c/19.c "$lab_dir/locality-lab.c"`로 사본을 만든다. `MODEL_LINE_BYTES = 4`를 `MODEL_LINE_BYTES = 8`로 바꾸고, 위 빌드 명령의 소스를 사본으로 바꾼다. 각 순회의 전환 수를 예측한 뒤 실행한다.

오프셋과 합은 그대로다. 폭 8에서 행 우선의 라인 열은 `0` 여덟 번 뒤 `1` 네 번이라 한 번 전환한다. 열 우선에서는 각 열마다 `0, 0, 1`을 방문한다. 열 내부 네 번과 다음 열로 넘어가는 세 번을 더하면 일곱 번이다.

## 참고 자료

- [C17 투표 초안 N2176 §6.2.5, §6.5.2.1, §6.5.3.4](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 캐시와 메모리 지역성

공간 지역성은 가까운 주소에 연이어 접근하는 특성이고, 시간 지역성은 최근에 접근한 데이터를 다시 사용하는 특성이다. 이 예제는 주소를 출력하는 대신 논리적 오프셋으로 접근 순서를 설명한다. 캐시 상태나 처리 시간은 실험에 포함하지 않는다.

### 독립 컴파일러 실험

관찰 결과가 최적화 수준에 관계없이 같은지 비교한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -O0 examples/c/19.c -o "$lab_dir/locality-O0"
cc -std=c17 -Wall -Wextra -Werror -pedantic -O2 examples/c/19.c -o "$lab_dir/locality-O2"
"$lab_dir/locality-O0" > "$lab_dir/locality-O0.txt"
"$lab_dir/locality-O2" > "$lab_dir/locality-O2.txt"
diff -u examples/c/expected/19.txt "$lab_dir/locality-O0.txt"
diff -u "$lab_dir/locality-O0.txt" "$lab_dir/locality-O2.txt"
```

### 난이도별 실습 및 해설

**배열 전체를 한 모형 라인에 넣는다.** 사본의 `MODEL_LINE_BYTES`를 `12`로 바꾸고 다시 빌드·실행한다. 두 순회 모두 `L0`만 사용하고 전환은 `0`이다. 합은 여전히 `78`이며 접근 순서는 서로 다르다. 접근 순서가 다르다는 사실만으로 전환 수나 실행 시간에 차이가 난다고 단정할 수 없다.

### 어셈블리 재현 방법

아래 명령은 호스트 컴파일러의 어셈블리를 생성한다. C의 접근 순서와 오프셋 설명을 확인할 때는 위 출력 표를 사용한다. 여기에는 `printf`도 포함되므로 어셈블리의 명령 수로 두 순회의 메모리 성능을 평가하기 어렵다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -O2 -S examples/c/19.c -o "$lab_dir/locality.s"
```

[20강 성능 측정](performance-measurement.md)에서는 별도의 실험에서 측정 조건과 반복을 통제하는 방법을 다룬다.
