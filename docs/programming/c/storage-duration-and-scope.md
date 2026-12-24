# 11. 저장 기간과 스코프

## 학습 목표

- 함수를 여러 번 호출할 때 자동 지역 객체와 정적 지역 객체의 값이 어떻게 달라지는지 예측한다.
- 이름을 사용할 수 있는 범위와 객체가 살아 있는 기간을 선언별로 구분한다.
- 두 스레드가 공유 카운터를 갱신하는 실습에서 원자 연산과 스레드 종료 대기의 역할을 설명한다.

## 핵심 개념

스코프(범위)는 **이름**을 사용할 수 있는 소스 코드 영역이고, 저장 기간은 **객체**의 수명이 지속되는 방식을 정한다. 함수 본문에서 선언한 `automatic`과 `persistent`는 둘 다 블록 스코프를 가지며 연결(linkage)이 없다. `main`은 두 이름을 직접 사용할 수 없다.

| 선언 | 이름의 스코프 | 객체의 저장 기간과 초기화 |
|---|---|---|
| `unsigned automatic = 0;` | 선언자 뒤부터 함수 본문의 닫는 중괄호까지 | 자동 저장 기간. 이 예제에서는 호출마다 별도 객체가 생기고 선언을 실행할 때 `0`으로 초기화된다. |
| `static unsigned persistent;` | 선언자 뒤부터 같은 함수 본문의 닫는 중괄호까지 | 정적 저장 기간. 프로그램 시작 전에 `0`으로 초기화되고 프로그램 실행 동안 같은 객체가 유지된다. |

파일 범위의 객체 선언에 붙인 `static`은 이름에 내부 연결을 부여하므로 다른 번역 단위에서 그 이름으로 같은 객체를 참조할 수 없다. 예제의 블록 범위 `static unsigned persistent;`는 객체에 정적 저장 기간을 부여하며, 이름에는 연결이 없다.

C17에는 정적·스레드·자동·할당 저장 기간이 있다. `_Thread_local` 객체는 스레드마다 별도로 존재한다. [다음 강의](dynamic-memory.md)의 할당 객체는 해제할 때까지 유지되며, 그 주소를 담은 포인터 변수는 별도의 객체다.

## 실행 예제

`show_counts`를 세 번 호출한다. 첫 호출이 끝난 뒤 어느 값이 다음 호출에 남는지, 그리고 세 번째 줄의 두 숫자가 무엇일지 먼저 적어 보자.

```c
--8<-- "examples/c/11.c"
```

저장소 루트에서 컴파일하고 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic examples/c/11.c -o "$lab_dir/counts"
"$lab_dir/counts"
```

예상 출력

```text
--8<-- "examples/c/expected/11.txt"
```

각 호출에서 `automatic`은 `0`에서 출발해 한 번 증가한다. `persistent`의 초기화는 한 번이고 세 호출 모두 같은 객체를 증가시킨다.

## 시스템 및 CPU 관점

컴파일러는 주소를 외부에 제공할 필요가 없는 자동 객체를 레지스터에 두거나 값 계산을 상수로 바꿀 수 있다. 정적 객체의 초기값을 실행 파일의 데이터 영역이나 영 초기화 영역으로 표현하는 것도 구현 선택이다. 예제에서 비교할 기준은 두 객체의 주소나 배치 위치를 제외한 출력값이다.

## 실습 및 해설

1. **호출 수와 초기값을 바꾸기.** `cp examples/c/11.c "$lab_dir/counts.c"`로 사본을 만든다. `automatic = 0`을 `automatic = 4`로, `static unsigned persistent;`를 `static unsigned persistent = 10;`으로 바꾸고 반복 조건을 `call < 4`로 바꾼다. 위 빌드 명령에서 소스 경로만 `"$lab_dir/counts.c"`로 바꿔 실행한다. `automatic=5`는 네 줄 모두 같고, `static` 값은 `11`, `12`, `13`, `14`다. 호출이 끝나도 정적 초기화는 반복되지 않는다.
2. **블록 내부에서 이름 가리기.** 원본을 다시 복사한 뒤 `show_counts`의 `printf` 다음에 아래 블록을 넣어 같은 명령으로 실행한다.

    ```c
    {
        unsigned automatic = 20;
        printf("inner=%u\n", automatic);
    }
    printf("outer=%u\n", automatic);
    ```

    매 호출에서 `inner=20`, `outer=1`이 이어진다. 안쪽 선언은 같은 이름을 잠시 가리지만 바깥 객체는 살아 있고 그 값도 그대로다. 함수가 반환되면 바깥의 자동 객체도 수명이 끝난다. 그 객체의 주소를 반환해 호출자가 사용하거나, 저장해 둔 주소를 수명 종료 뒤에 사용하면 안 된다. 호출자가 값이 필요하면 값을 반환하거나, 호출자가 소유한 객체에 결과를 쓴다.

## 참고 자료

- [C17 투표 초안 N2176 §6.2.1, §6.2.2, §6.2.4, §6.7.9](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 저장 기간과 스코프

### 동작 모델

| 시점 | 자동 객체 | 정적 객체 |
|---|---|---|
| 프로그램 시작 전 | 아직 호출되지 않음 | `0`으로 초기화 |
| 첫 호출 종료 | 첫 객체의 수명 종료 | 값 `1` 유지 |
| 다음 호출의 선언 실행 | 새 객체를 `0`으로 초기화 | 앞 호출이 남긴 값 `1`로 계속 진행 |

### 독립 컴파일러 실험

원본을 `-O0`, `-O2`로 각각 빌드한다. 두 실행의 stdout을 비교해 앞에서 예측한 결과가 유지되는지 확인한다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -O0 examples/c/11.c -o "$lab_dir/counts-O0"
cc -std=c17 -Wall -Wextra -Werror -pedantic -O2 examples/c/11.c -o "$lab_dir/counts-O2"
"$lab_dir/counts-O0" > "$lab_dir/O0.txt"
"$lab_dir/counts-O2" > "$lab_dir/O2.txt"
diff -u "$lab_dir/O0.txt" "$lab_dir/O2.txt"
```

### CPU 실행 및 성능 분석

동시 호출에서 `++persistent`는 공유하는 비원자 객체에 대한 읽기와 쓰기를 수행한다. 같은 객체를 적절한 동기화 없이 동시에 갱신하면 데이터 경쟁이며 C17에서 정의되지 않은 동작이다. 정적 저장 기간은 객체의 생존 기간을 정하고, 원자 타입과 연산이 갱신의 원자성을 제공한다.

### 난이도별 실습 및 해설

**고급. 원자 카운터를 두 스레드로 검증하기.** C17 `<threads.h>`와 `<stdatomic.h>`를 지원하는 환경에서 다음 코드를 `"$lab_dir/atomic-count.c"`에 저장한다. 두 작업자가 합계 `2000`을 만드는 이유를 먼저 설명한 뒤 실행한다.

```c
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <threads.h>

static atomic_uint count;

static int add_counts(void *argument) {
    (void)argument;
    for (unsigned i = 0; i < 1000; ++i) {
        atomic_fetch_add_explicit(&count, 1u, memory_order_relaxed);
    }
    return 0;
}

int main(void) {
    thrd_t first, second;
    if (thrd_create(&first, add_counts, NULL) != thrd_success) {
        return EXIT_FAILURE;
    }
    if (thrd_create(&second, add_counts, NULL) != thrd_success) {
        thrd_join(first, NULL);
        return EXIT_FAILURE;
    }
    int first_status = thrd_join(first, NULL);
    int second_status = thrd_join(second, NULL);
    if (first_status != thrd_success || second_status != thrd_success) {
        return EXIT_FAILURE;
    }

    unsigned total = atomic_load_explicit(&count, memory_order_relaxed);
    printf("total=%u\n", total);
    return total == 2000u ? EXIT_SUCCESS : EXIT_FAILURE;
}
```

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -pthread "$lab_dir/atomic-count.c" -o "$lab_dir/atomic-count"
"$lab_dir/atomic-count"
```

예상 출력은 `total=2000`이다. 파일 범위의 `count`는 정적 저장 기간을 가지며 프로그램 시작 전에 0으로 초기화된다. `atomic_fetch_add_explicit`는 읽기·수정·쓰기를 하나의 원자 연산으로 수행한다. 각 스레드의 종료는 성공한 `thrd_join`과 동기화하므로 출력 시점에는 두 작업자가 모두 끝났다. 갱신 순서는 달라질 수 있지만 합계는 같다. 이 실습의 `memory_order_relaxed`는 카운터 외에 다른 데이터를 게시할 필요가 없을 때 사용한다.

### 참고 자료

- [C17 투표 초안 N2176 §5.1.2.4, §7.17.2, §7.17.3, §7.17.7.5, §7.26.5.6](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
