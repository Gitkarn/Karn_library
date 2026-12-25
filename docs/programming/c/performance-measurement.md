# 20. 성능 측정

## 학습 목표

- 프로세서 사용 시간과 실제 경과 시간을 구분하고 출력 단위를 확인한다.
- 반복 횟수와 최적화 수준을 한 번에 하나씩 바꿔 측정 결과를 비교한다.
- 반복 표본의 변동을 기록하고 행·열 순회의 결과 합과 시간 통계를 서로 다른 항목으로 읽는다.

## 핵심 개념

[19강 캐시와 지역성](cache-and-locality.md)에서는 배열 접근 순서를 관찰했다. 이번 강의에서는 실제 시간을 재기 전에 측정 대상과 단위를 정한다. ISO C의 `clock()`은 프로세서 사용 시간을 나타낸다. POSIX의 `clock_gettime(CLOCK_MONOTONIC, ...)`은 두 시점 사이의 경과 시간을 재는 데 쓸 수 있다. 워밍업, 반복 횟수와 실행 환경도 함께 기록한다.

## 실행 예제

`clock()`을 두 번 호출해 반복문의 앞뒤를 잰다. 출력 한 줄의 단위와 소수점 자릿수를 실행 전에 예측한다.

```c
--8<-- "examples/c/20.c"
```

저장소 루트에서 실행:

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/20.c -o "$lab_dir/cpu-time"
"$lab_dir/cpu-time"
```

## 시스템 및 CPU 관점

성공하면 CPU 시간 초를 소수점 이하 여섯 자리로 출력한다. `clock()`이 실패하면 측정값 없이 실패 상태로 끝난다. 출력 자릿수는 표시 형식이며, 시계가 그만큼 잘게 시간을 구분한다는 뜻은 아니다. CPU 주파수, 스케줄링, 캐시 상태는 측정에 영향을 줄 수 있다.

## 실습 및 해설

**문제 1.** 한 번의 측정으로 결론을 내려도 되나?

**해설:** 아니다. 반복 및 환경 통제가 필요하다.

**문제 2.** 반복 횟수와 최적화 수준 중 하나만 바꿀 때 어떤 비교가 가능한가? 먼저 같은 `-O0`에서 반복 횟수만 바꾸고, 이어 반복 횟수를 고정해 두 최적화 수준을 비교한다.

저장소 루트에서 `lab_dir`에 사본을 만들고 그 파일로 실험한다.

```bash
cp examples/c/20.c "$lab_dir/cpu-time.c"
sed 's/iterations = 10000u/iterations = 100000u/' \
  "$lab_dir/cpu-time.c" > "$lab_dir/cpu-time-100000.c"
cc -std=c17 -Wall -Wextra -Werror -pedantic -O0 \
  "$lab_dir/cpu-time.c" -o "$lab_dir/cpu-time-baseline"
cc -std=c17 -Wall -Wextra -Werror -pedantic -O0 \
  "$lab_dir/cpu-time-100000.c" -o "$lab_dir/cpu-time-O0"
cc -std=c17 -Wall -Wextra -Werror -pedantic -O2 \
  "$lab_dir/cpu-time-100000.c" -o "$lab_dir/cpu-time-O2"
for sample in 1 2 3; do
  printf 'sample %s 10000 -O0: ' "$sample"
  "$lab_dir/cpu-time-baseline"
  printf 'sample %s 100000 -O0: ' "$sample"
  "$lab_dir/cpu-time-O0"
  printf 'sample %s 100000 -O2: ' "$sample"
  "$lab_dir/cpu-time-O2"
done
```

**해설:** `10000 -O0`과 `100000 -O0`은 반복 횟수만 다르다. `100000 -O0`과 `100000 -O2`는 최적화 수준만 다르다. 각 설정의 세 결과를 모아 변동을 비교한다. 시계가 짧은 작업을 구분하지 못하면 `0.000000`이 나올 수 있으며, 반복 횟수가 10배라고 측정값의 비율까지 10배로 정해지지는 않는다.

## 참고 자료

- [언어 레퍼런스](https://en.cppreference.com/w/c/language.html)
- [C17 투표 초안 N2176 §7.27.1, §7.27.2.1](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)

## 심화 교재: 성능 측정과 재현성

`CLOCK_MONOTONIC`은 시스템 날짜나 시간을 변경해도 그 변경에 따라 갑자기 건너뛰지 않는 시계다. 두 시각의 차이로 경과 시간을 잰다. 아래 POSIX 예제는 시스템 헤더를 포함하기 전에 `_POSIX_C_SOURCE`를 `200809L`로 정의한다. Linux에서 엄격한 `-std=c17`로 빌드할 때도 `<time.h>`가 `clock_gettime` 선언과 `CLOCK_MONOTONIC`을 노출한다. POSIX 환경에서 실행한다.

```mermaid
flowchart LR
    A["Experiment design"] --> B["Warmup"]
    B --> C["Repeated measurement"]
    C --> D["Statistics"]
    D --> E["Hypothesis check"]
```

### 독립 컴파일러 실험

```c
unsigned work(unsigned x) {
    return x * 3u + 1u;
}
```

대표적인 AArch64 명령 조각 (실제 컴파일 출력 아님):

```asm
add w0,w0,w0,lsl #1
add w0,w0,#1
ret
```

짧은 함수의 실행 시간은 타이머 오버헤드에 묻힐 수 있다. IPC = instructions/cycles. 일정한 주파수에서 실행 시간은 명령 수 × CPI / 주파수로 표현할 수 있다. 주파수가 변하면 구간별로 해석한다.

### 난이도별 실습 및 해설

**초급:** IPC가 높으면 항상 실행 시간이 짧은가? 아니다. 명령 수와 주파수가 다를 수 있다.

**중급:** 최적화 전후 work의 명령을 비교한다. 상수 곱셈이 shift/add로 변환될 수 있으나 실제 출력을 확인한다.

**고급:** 같은 `1024 × 1024` 배열을 행 우선과 열 우선으로 읽고 두 순회의 경과 시간을 비교한다. 각각 한 번 워밍업하고, 측정 순서를 번갈아 바꾸면서 일곱 번씩 잰다. 각 실행의 합이 `524288`인지 검사한다. 배열 값은 `0`과 `1`이 번갈아 나오므로 전체 원소의 절반을 더한 값이다.

[19강 캐시와 지역성](cache-and-locality.md)의 4바이트 라인 모형은 배열 안의 오프셋으로 라인 전환을 센다. 실제 CPU의 캐시 라인 크기와 정렬은 장비와 배치의 영향을 받는다. 여기서는 실제 장비에서 경과 시간을 재므로 모형의 전환 횟수를 측정값이나 캐시 미스 수로 해석할 수 없다.

```c
--8<-- "examples/c/benchmark/locality.c"
```

저장소 루트에서 최적화 수준별로 빌드하고 각각 세 번 실행한다.

```bash
lab_dir=$(mktemp -d)
for opt in O0 O2; do
  cc -std=c17 -Wall -Wextra -Werror -pedantic "-$opt" \
    examples/c/benchmark/locality.c -o "$lab_dir/locality-$opt"
done
for sample in 1 2 3; do
  for opt in O0 O2; do
    printf 'run %s -%s\n' "$sample" "$opt"
    "$lab_dir/locality-$opt"
  done
done
```

x86-64 Linux와 GCC 15.2에서 `-O2`로 빌드해 얻은 한 번의 출력이다.

```text
sum=524288 samples=7
rows (ms): min=0.280 median=0.290 max=0.310
columns (ms): min=0.876 median=0.919 max=1.114
```

**해설:** 합과 표본 수는 모든 실행에서 같고, 각 순회의 시간은 `0 ≤ 최솟값 ≤ 중앙값 ≤ 최댓값`을 만족한다. 시간 자체에는 고정 정답이 없다. 위 실행에서는 행 우선 순회가 더 빨랐다. C의 2차원 배열은 행 안에서 인접한 원소가 연속하므로 행 우선 순회가 캐시 지역성에 유리할 수 있다. 캐시 상태, CPU 주파수, 스케줄링, 최적화 수준에 따라 값과 차이가 달라진다. 이 예제는 `volatile` 배열을 사용해 원소 읽기가 최적화로 사라지지 않게 한다. 이 조건에서 측정한 수치를 일반 배열 순회의 속도로 그대로 적용할 수는 없다.

먼저 같은 최적화 수준에서 실행을 반복해 중앙값이 흔들리는 범위를 기록한다. 이어 행과 열을 따로 놓고 `-O0`과 `-O2`의 중앙값을 비교한다. 두 빌드의 차이가 반복 실행 사이의 변동과 비슷하면 이번 측정만으로 최적화 효과를 판단하기 어렵다.

Linux에 `perf`가 있고 성능 카운터 사용 권한이 있으면 프로그램 전체의 카운터도 볼 수 있다. 이 값에는 배열 초기화와 두 순회가 모두 포함된다. 개별 순회는 위 프로그램의 출력에서 비교한다.

```bash
perf stat -r 10 -e cycles,instructions,task-clock "$lab_dir/locality-O2"
```

### 어셈블리 재현 방법

`work` 함수를 `lab.c`로 저장하고 현재 환경의 C 컴파일러로 번역한다.

```bash
cc -std=c17 -O0 -S lab.c -o O0.s
cc -std=c17 -O2 -S lab.c -o O2.s
diff -u O0.s O2.s || true
```

- [GCC 최적화 옵션](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
- [Linux perf stat](https://man7.org/linux/man-pages/man1/perf-stat.1.html)
- C17 트랙의 마지막 강의다. [C 학습 순서](index.md)에서 앞 강의들을 다시 찾을 수 있다.
