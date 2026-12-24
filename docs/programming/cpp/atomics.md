# 27. Atomics

[26. 스레드](threads.md)에서 스레드를 시작하고 종료를 기다렸다. 이번에는 메인 스레드와 작업 스레드가 같은 이벤트 카운터를 갱신한다. 두 스레드가 각각 1을 더했는데 결과가 1이 되는 순서를 먼저 재현한다.

[26. 스레드](threads.md)에서 뮤텍스로 공유 집계를 보호했다. 이번 강의는 공유 값에 대한 개별 연산을 원자적으로 수행하는 표준 도구를 살펴본다.

## 학습 목표

- 원자적 읽기·수정·쓰기(RMW)와 분리된 `load` 및 `store`를 구분한다.
- 데이터 경쟁 없이 갱신이 누락되는 실행을 설명한다.
- `relaxed` 카운터의 최종 값을 읽을 때 `join`이 맡는 역할을 설명한다.
- 카운터 하나를 갱신하는 요구와 여러 객체를 일관되게 공개하는 요구를 구분한다.

## 핵심 개념

### 두 번의 원자 연산과 한 번의 RMW

`std::atomic<int>`에 대한 `load`는 값을 읽고 `store`는 값을 쓴다. 각 호출은 원자적이다. 두 호출 사이에는 상대 스레드의 호출이 들어갈 수 있다. 두 스레드가 모두 0을 읽어 각자 1을 계산하면 둘 다 1을 저장한다. 같은 위치에 대한 이 접근은 모두 원자적이므로 데이터 경쟁 없이 한 번의 갱신이 누락된다. [N4861 [intro.races]](https://timsong-cpp.github.io/cppwp/n4861/intro.races)

`fetch_add(1, order)`는 한 번의 원자적 RMW로 값을 증가시키고 이전 값을 반환한다. 한 원자 객체를 수정하는 연산들은 그 객체의 수정 순서에 놓인다. RMW의 읽기는 그 순서에서 자기 쓰기 바로 앞의 값을 읽는다. 0에서 두 번 증가하면 첫 RMW의 이전 값은 0, 다음 RMW의 이전 값은 1이고 최종 값은 2다. 어느 스레드가 먼저 증가하는지는 달라질 수 있다. [N4861 [atomics.order]](https://timsong-cpp.github.io/cppwp/n4861/atomics.order) · [N4861 [atomics.types.int]](https://timsong-cpp.github.io/cppwp/n4861/atomics.types.int)

### 카운트 누적과 종료 시점

`memory_order_relaxed`를 전달해도 `fetch_add`는 원자적 RMW이며 수정 순서 규칙을 따른다. 이벤트 수만 모으는 이 예제에서 다른 객체의 값을 카운터와 함께 공개할 필요는 없다. 작업 스레드의 완료는 성공한 `join()`의 반환과 synchronizes-with 관계를 맺는다. 작업 스레드의 증가 연산은 완료보다 앞서고, 메인 스레드의 최종 읽기는 `join` 반환 뒤에 온다. 따라서 작업 스레드의 증가 연산은 최종 읽기보다 happens-before다. 메인 스레드 자신의 증가도 같은 스레드 안에서 최종 읽기보다 앞선다. 이 두 관계와 원자 객체의 쓰기-읽기 일관성 규칙으로 마지막 누적값을 읽는다. [N4861 [thread.thread.member]](https://timsong-cpp.github.io/cppwp/n4861/thread.thread.member) · [N4861 [intro.races]](https://timsong-cpp.github.io/cppwp/n4861/intro.races)

## 실행 예제

두 번째 줄의 합을 계산하고, 첫 줄에서 어느 연산이 두 스레드의 읽기를 모두 먼저 끝내게 하는지 찾는다.

```cpp
--8<-- "examples/cpp/27.cpp"
```

저장소 루트에서 빌드하고 실행한다.

```bash
lab_dir=$(mktemp -d)
c++ -std=c++20 -pthread -Wall -Wextra -Werror -pedantic examples/cpp/27.cpp -o "$lab_dir/atomics"
"$lab_dir/atomics"
```

예상 출력

```text
--8<-- "examples/cpp/expected/27.txt"
```

| 단계 | 메인 스레드와 작업 스레드가 하는 일 |
|---|---|
| 분리 연산 | 각각 0을 읽고 배리어에 도착한다. 두 도착이 끝나면 각각 1을 저장한다. |
| RMW | 각각 1,000번 증가시킨다. 수정 순서에 2,000번의 증가가 들어간다. |
| 출력 | 각 작업 스레드를 `join`한 뒤 메인 스레드가 결과를 출력한다. |

`std::barrier`에는 메인 스레드와 작업 스레드가 참여한다. 두 참여자의 읽기가 끝나야 양쪽이 저장으로 진행한다. 생성하는 작업 스레드는 이 실험에서 하나뿐이다. 생성이 실패하면 메인 스레드도 배리어에 들어가기 전에 예외가 전파된다. [N4861 [thread.barrier.class]](https://timsong-cpp.github.io/cppwp/n4861/thread.barrier.class) · [N4861 [thread.thread.constr]](https://timsong-cpp.github.io/cppwp/n4861/thread.thread.constr)

## 시스템 및 CPU 관점

하나의 카운터를 여러 코어에서 계속 갱신하면 해당 캐시 라인의 쓰기 권한이 코어 사이에서 이동할 수 있다. `relaxed`여도 RMW 자체의 원자성은 필요하므로 같은 카운터를 둘러싼 경합은 남는다. 작업별 집계를 끝에 합치는 방식은 중간 합계를 실시간으로 공유할 필요가 없을 때 갱신을 모을 수 있다. 첫 실험에는 배리어가 들어가므로 두 실험의 시간만 재서 원자 명령의 비용을 비교할 수 없다.

## 심화 교재

### 보호하는 범위 고르기

| 요구 | 필요한 관계 |
|---|---|
| 한 카운터에 증가를 빠짐없이 누적하기 | 카운터에 대한 원자적 RMW |
| 작업이 끝난 뒤 최종 누적값 읽기 | 작업 완료와 읽기를 잇는 `join` 및 카운터의 원자 연산 |
| 두 필드를 한 시점의 값으로 함께 읽기 | 두 필드의 접근에 같은 뮤텍스처럼 하나의 보호 범위를 적용 |
| 카운터와 별개인 결과를 작업 도중 공개하기 | 결과 쓰기와 읽기를 잇는 공개 프로토콜 |

`completed.fetch_add(1)`과 `bytes.fetch_add(512)`를 연달아 실행해도 다른 스레드가 두 호출 사이에 두 카운터를 읽을 수 있다. 각 원자 객체에는 자신의 수정 순서가 있다. 기본 순서인 `seq_cst`도 두 호출을 한 연산으로 합치지 않는다. [N4861 [atomics.order]](https://timsong-cpp.github.io/cppwp/n4861/atomics.order)

## 실습 및 해설

각 실습은 원본 예제의 새 사본에서 시작한다. `cp examples/cpp/27.cpp "$lab_dir/atomics-lab.cpp"`로 복사하고 앞의 빌드 명령에서 소스 경로를 사본으로 바꾼다.

??? question "초급. 누적 횟수 바꾸기"
    `increments_per_thread`를 `3`으로 바꾸고 두 줄을 예측한 뒤 실행한다.

    ??? success "해설"
        분리 연산은 여전히 1이고 둘째 줄은 `fetch_add (2 x 3 attempts): 6`이다. 반복 횟수는 두 번째 실험에만 적용된다.

??? question "중급. 분리 연산에 더 강한 순서 적용하기"
    `split_increment` 안의 두 `memory_order_relaxed`를 `memory_order_seq_cst`로 바꾼 뒤 실행한다.

    ??? success "해설"
        첫 줄의 값은 여전히 1이다. 배리어가 두 읽기를 두 저장보다 먼저 끝내므로 각 스레드는 0을 읽고 1을 저장한다.

??? question "고급. 배리어 뒤에서 RMW 실행하기"
    `split_increment` 본문을 아래 코드로 바꾼다. 첫 출력 라벨을 `one RMW per thread (2 attempts): `로 바꾸고 실행한다.

    ```cpp
    both_loaded.arrive_and_wait();
    split_count.fetch_add(1, std::memory_order_relaxed);
    ```

    ??? success "해설"
        첫 줄의 값은 2다. 배리어 뒤에서 두 참여자가 각자 한 번의 RMW를 실행한다. 두 번째 RMW는 수정 순서에서 바로 앞의 값을 읽는다.

## 확인 퀴즈

??? question "Q1. atomic load와 store만 썼는데 왜 증가가 하나 빠지는가?"
    ??? success "정답과 해설"
        각 연산 사이에서 두 스레드가 같은 이전 값을 읽었다. 두 쓰기가 같은 새 값을 저장한다.

??? question "Q2. relaxed fetch_add는 어떤 값을 반환하는가?"
    ??? success "정답과 해설"
        증가 직전의 값을 반환한다. `relaxed`에서도 RMW의 읽기는 수정 순서에서 바로 앞의 값을 읽는다.

??? question "Q3. 최종 load만 acquire로 바꾸면 작업 완료까지 기다리는가?"
    ??? success "정답과 해설"
        한 번 읽고 반환한다. 예제에서는 `join`이 완료까지 기다리고 종료와 읽기 사이의 순서를 만든다.

??? question "Q4. 두 atomic 카운터를 갱신하면 다른 스레드가 한 쪽 갱신만 관찰할 수 있는가?"
    ??? success "정답과 해설"
        가능하다. 두 개의 호출 사이에도 읽기가 실행될 수 있다. 일관된 쌍이 필요하면 보호 범위를 두 필드에 걸친다.

??? question "Q5. 출력이 같으면 데이터 경쟁 검사까지 끝났는가?"
    ??? success "정답과 해설"
        출력 비교는 계산 결과를 확인한다. 데이터 경쟁 여부는 충돌하는 접근이 원자적인지, 일반 메모리 접근 사이에 happens-before가 있는지 따로 확인한다.

[28. 메모리 모델](memory-model.md)에서는 작업 스레드의 종료를 기다리지 않고 원자 상태를 통해 일반 객체의 결과를 공개한다.

## 참고 자료

- [WG21 C++20 작업 초안 N4861](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf)
- [N4861 [atomics.order] — 메모리 순서와 RMW](https://timsong-cpp.github.io/cppwp/n4861/atomics.order)
- [N4861 [intro.races] — 데이터 경쟁과 일관성](https://timsong-cpp.github.io/cppwp/n4861/intro.races)
- [N4861 [thread.thread.member] — join과 스레드 완료](https://timsong-cpp.github.io/cppwp/n4861/thread.thread.member)
