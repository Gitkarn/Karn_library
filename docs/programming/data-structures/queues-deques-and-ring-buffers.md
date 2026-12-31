# 05. 큐·덱과 원형 버퍼

예상 소요 50분 · 선행 지식 [02강 배열](arrays-and-amortized-analysis.md)과 [04강 스택](stacks-and-bracket-matching.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    고정 용량 큐에서 첫 원소의 위치와 저장 개수를 기록하면 슬롯을 재사용하면서 빈 상태와 포화 상태를 구별할 수 있다.

## 이번 강의의 목표

- 큐와 덱이 어느 끝에 넣고 뺄 수 있는지 설명한다.
- 논리 순서와 실제 배열 인덱스를 분리해 순환을 추적한다.
- 빈 큐, 꽉 찬 큐, 용량 1의 동작을 검증한다.

## 먼저 예측해 보기

~~~python
from collections import deque
waiting = deque(["A", "B"])
waiting.append("C")
waiting.appendleft("X")
print(waiting.popleft(), list(waiting))
~~~

어떤 값이 먼저 나오며, 처음의 두 값은 어떤 순서로 남을까?

## 이론 1. 큐와 덱의 연산 계약

큐는 먼저 넣은 원소를 먼저 꺼내는 선입선출(FIFO) 자료형이다. 뒤에 넣는 연산을 enqueue, 앞에서 제거하며 돌려주는 연산을 dequeue라고 부른다. 덱(deque)은 앞과 뒤 양쪽에서 삽입과 삭제를 허용한다. 일반 대기열은 뒤로 추가하고 앞에서 꺼낸다. 긴급 작업을 앞에 끼울 수 있다면 덱의 앞 삽입이라는 별도 정책을 사용한 것이다.

| 언어 | 양끝 접근과 경계 처리 |
|---|---|
| Python | `collections.deque`에서 `append`와 `popleft`로 큐를 구성한다. `appendleft`와 `pop`도 제공하며 빈 덱의 두 제거 연산은 `IndexError`를 낸다. |
| C17 | 표준 큐·덱이 없다. 배열과 길이로 원형 버퍼를 구현하고 성공 여부와 결과값을 별도로 반환할 수 있다. |
| C++20 | `std::deque`의 `push_back`, `front`, `pop_front`를 사용할 수 있다. `empty()`를 먼저 확인하며 `pop_front()`는 값을 돌려주지 않는다. |
| Rust | `VecDeque`는 성장 가능한 원형 버퍼다. `push_back`으로 추가하고 `pop_front()`의 `Option<T>`로 빈 상태를 확인한다. |

Python의 리스트 앞을 `pop(0)`으로 제거하면 뒤에 남은 원소들이 이동한다. `deque`의 양끝 추가와 제거는 대략 상수 시간이다. 큐라는 계약만 알아서는 내부 저장 방식까지 결정할 수 없다.

!!! warning "흔한 오해"
    덱을 쓰기만 하면 FIFO가 되는 것은 아니다. 뒤에 추가하고 앞에서 꺼낸다는 호출 규칙도 지켜야 한다.

## 이론 2. 용량과 순환 인덱스

용량 `c > 0`인 배열에서 `head`는 앞 원소의 물리 인덱스, `size`는 저장 개수다. `0 <= head < c`, `0 <= size <= c`를 유지한다. 앞에서부터 `i`번째 원소는 슬롯 `(head + i) % c`에 있으며, 여기서 `0 <= i < size`다. 추가할 자리는 `(head + size) % c`로 구한다. 앞에서 제거할 때는 `head`를 한 칸 순환시키고 `size`를 줄인다.

| 단계 | 슬롯 0 · 1 · 2 | `head` | `size` | 논리 순서 |
|---|---|---|---|---|
| 시작 | · · · | 0 | 0 | 빈 상태 |
| A, B, C 추가 | A B C | 0 | 3 | A → B → C |
| 앞에서 A 제거 | · B C | 1 | 2 | B → C |
| D 추가 | D B C | 1 | 3 | B → C → D |
| B, C, D 제거 | · · · | 1 | 0 | 빈 상태 |

D를 추가할 때 다음 위치는 `(1 + 2) % 3 = 0`이다. 배열의 뒤에 남은 B, C를 옮기지 않아도 논리 순서를 유지한다. 마지막 단계에서도 `head`를 0으로 되돌릴 필요가 없다.

!!! warning "흔한 오해"
    빈 상태와 포화 상태에서는 모두 `(head + size) % c == head`다. 두 상태를 구분하는 값은 `size`다.

## 이론 3. 경계 정책과 비용

이 강의의 구현은 빈 큐를 꺼내면 `IndexError`, 꽉 찬 큐에 추가하면 `OverflowError`를 내고 기존 상태를 유지한다. 용량 1에서는 두 인덱스가 늘 0이며 개수가 0과 1을 오간다. 용량 0은 생성 시 거부한다. 제거한 슬롯에 `None`을 대입하면 이전 객체의 참조를 놓을 수 있다. 저장값으로도 `None`을 허용하므로 개수로 유효한 슬롯을 판정한다.

| 목적 | 포화 시 선택 |
|---|---|
| 모든 작업을 보존하는 큐 | 호출에 실패를 돌려주고 호출자가 재시도 여부를 정한다. |
| 최근 관측값 보관 | `deque(maxlen=c)`에 뒤로 추가하면 꽉 찬 경우 반대쪽의 가장 오래된 값이 사라진다. |
| 크기 제한이 없는 큐 | 공간을 늘리고 논리 순서대로 옮긴다. 확장하는 호출은 기존 원소 수에 비례한다. |

초기 슬롯 준비는 `Θ(c)` 시간과 공간이 든다. 생성 뒤에는 기존 원소를 움직이지 않으므로 고정 용량 예제의 추가·제거는 각각 `Θ(1)`이다.

!!! warning "흔한 오해"
    `deque(maxlen=c)`의 뒤 추가는 포화 시 실패하는 예제와 경계 정책이 다르다. 누락을 허용할 수 있는지 먼저 정한다.

## 예시 따라가기

D를 넣은 뒤 물리 배열과 꺼낸 순서를 비교한다. `if __name__ == "__main__"` 아래의 시연은 파일을 직접 실행했을 때만 동작한다.

저장소 루트에서 `python3 examples/data-structures/queues-deques-and-ring-buffers/demo.py`를 실행한다.

```python
--8<-- "examples/data-structures/queues-deques-and-ring-buffers/demo.py"
```

```text
--8<-- "examples/data-structures/queues-deques-and-ring-buffers/demo.expected"
```

## 직접 해 보기

1. 양의 용량과 올바른 `head`, `size`를 받는 `ring_values`를 작성해 앞에서 뒤 순서로 새 리스트를 반환한다.
2. `keep_latest`는 음이 아닌 용량을 받아 최근 원소를 오래된 것부터 반환한다. 용량 0이면 빈 결과를 반환한다.
3. `take_turns`는 큐 맨 앞 참가자를 뒤로 보내는 선택을 `count`번 수행한다. 참가자가 없다면 빈 결과를 반환한다.

```python
--8<-- "examples/data-structures/queues-deques-and-ring-buffers/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. 오프셋을 0부터 `size - 1`까지 증가시키며 모듈러 연산으로 슬롯을 계산한다. 비어 있으면 반복도 없다.
    2. 크기 제한이 있는 덱에 차례대로 추가하면 오래된 값부터 사라진다. `maxlen=0`에서는 모든 값이 버려진다.
    3. 선택한 사람을 즉시 뒤로 돌려보낸다. 참가자가 한 명이면 매번 그 사람이 선택된다.

    ```python
    --8<-- "examples/data-structures/queues-deques-and-ring-buffers/practice_solution.py"
    ```

    ```text
    --8<-- "examples/data-structures/queues-deques-and-ring-buffers/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 04강 복습 · 스택에 A, B 순으로 넣었다면 무엇을 먼저 꺼내는가?"
    꼭대기에 마지막으로 넣은 값을 확인한다.

    ??? success "정답과 해설"
        **B**. 스택은 후입선출이고, 같은 입력을 FIFO 큐에 넣으면 A가 먼저 나온다.

??? question "Q2. 용량 3, head가 2, size가 1일 때 삽입 위치는?"
    A) 0  B) 1  C) 2  D) 3

    ??? success "정답과 해설"
        **A**. `(2 + 1) % 3 = 0`이다.

??? question "Q3. 용량 1인 큐에서 저장된 None을 꺼낼 수 있는가?"
    저장값과 개수 중 무엇이 빈 상태를 나타내는가?

    ??? success "정답과 해설"
        **가능하다**. `size == 1`이면 값이 `None`이어도 읽을 수 있고 제거 후 `size == 0`이 된다.

??? question "Q4. 포화 상태에서 예제의 push를 호출하면 무엇이 유지되는가?"
    배열, 첫 인덱스, 사용 개수를 각각 생각한다.

    ??? success "정답과 해설"
        **셋 모두 유지된다**. 포화 검사를 수행한 뒤에만 슬롯에 쓴다.

??? question "Q5. 용량 2인 최신 기록 덱에 A, B, C를 추가하면?"
    `append`만 사용한다.

    ??? success "정답과 해설"
        **B, C**. 가득 찬 뒤에 C를 추가하면 반대쪽 끝의 A가 사라진다.

## 한 장 요약

- 큐는 뒤 추가와 앞 제거로 FIFO를 유지한다.
- 덱은 두 끝 모두에 삽입·삭제를 제공한다.
- 원형 인덱스로 배열 끝에서 처음으로 돌아온다.
- `size`의 양 끝값 0과 `c`로 빈 상태와 포화를 구별한다.
- 포화 정책에 따라 실패, 오래된 값 제거, 확장 중 하나를 선택한다.

다음 [06강 해시 테이블·충돌·부하율](hash-tables-and-load-factor.md)에서는 나머지 연산으로 키가 들어갈 버킷을 정한다.

## 더 읽기

- [Python 표준 라이브러리 · deque](https://docs.python.org/3.13/library/collections.html#collections.deque)
- [ISO C 작업반 WG14 · C17 표준 발행 정보](https://www.open-std.org/jtc1/sc22/wg14/www/projects)
- [C++20 작업 초안 N4861 · deque](https://timsong-cpp.github.io/cppwp/n4861/deque.overview)
- [Rust 표준 라이브러리 · VecDeque](https://doc.rust-lang.org/std/collections/struct.VecDeque.html)
