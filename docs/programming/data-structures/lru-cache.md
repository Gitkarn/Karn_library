# 15. 종합 실습 · LRU 캐시

예상 소요 65분 · 선행 지식 [03강 연결 리스트](linked-lists-and-boundaries.md), [06강 해시 테이블](hash-tables-and-load-factor.md), [07강 맵과 키 계약](sets-maps-and-key-contracts.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    해시 맵이 키로 노드를 찾고, 이중 연결 리스트가 그 노드를 최근 사용 위치로 옮긴다.

## 이번 강의의 목표

- 조회 성공과 기존 키 갱신이 최근 사용 순서를 어떻게 바꾸는지 추적한다.
- 해시 맵과 양방향 연결의 불변식을 유지하며 삽입과 퇴출을 구현한다.
- 용량 0·1, 조회 실패와 저장한 `None`을 검사한다.

## 먼저 예측해 보기

용량 2인 캐시에서 아래 연산을 순서대로 실행한다. 마지막 삽입 직후 어느 키가 남을까?

~~~text
put("a", 10) → put("b", 20) → get("a") → put("c", 30)
~~~

## 이론 1. 무엇을 최근 사용으로 볼까

LRU(least recently used)는 저장 한도를 넘을 때 가장 오래 사용하지 않은 항목을 퇴출하는 정책이다. 예제는 단일 실행 흐름에서 해시 가능한 키와 임의의 값을 저장한다. `get(key)`가 성공하면 값을 돌려주고 그 키를 최신으로 옮긴다. 실패하면 `KeyError`가 발생하고 순서는 그대로다. `put(key, value)`는 기존 키의 값을 교체하거나 새 키를 삽입하며 두 경우 모두 해당 키가 최신이 된다.

| 연산 | 오래된 쪽에서 최신 쪽 | 변화 |
|---|---|---|
| `put("a", 10)` | a | 새 키 |
| `put("b", 20)` | a → b | 새 키 |
| `get("a")` | b → a | a 조회 성공 |
| `put("c", 30)` | a → c | 공간을 넘겨 b 퇴출 |
| `put("a", 11)` | c → a | a의 값을 11로 교체 |
| `put("d", 40)` | a → d | c 퇴출 |

!!! warning "흔한 오해"
    가장 오래된 항목은 최초 삽입 시간만으로 고를 수 없다. 조회에 성공할 때도 순서가 바뀌므로 예측 문제에서 b가 퇴출된다.

## 이론 2. 해시 맵과 이중 연결 리스트

맵은 키를 실제 노드 객체에 연결한다. 리스트는 각 노드에 앞뒤 링크 `prev`, `next`를 두고 사용 순서대로 잇는다. 센티널 `_root`는 원형 리스트의 경계를 표시하는 전용 노드다. 빈 상태에서 양쪽 링크는 센티널 자신을 가리킨다. 비어 있지 않으면 `_root.next`가 가장 오래된 노드, `_root.prev`가 가장 최신 노드다. 노드의 키가 `None`일 수 있으므로 센티널은 객체 동일성으로 구분한다.

~~~text
빈 상태        root.next = root.prev = root
두 항목        root ⇄ b ⇄ a ⇄ root  (같은 root를 양쪽에 표시)
맵에서 조회    "b" ↦ b 노드,  "a" ↦ a 노드
~~~

노드를 떼려면 좌우 이웃을 서로 연결한다. 그 노드를 최신 쪽에 넣으려면 이전의 최신 노드와 센티널 사이에 끼운다. 삽입이 용량을 넘게 하면 `_root.next`를 맵과 리스트에서 모두 지운다. 연산이 끝나면 맵의 각 노드는 리스트에 정확히 한 번 존재하고, 붙어 있는 두 노드의 앞뒤 링크는 서로 일치해야 한다.

!!! warning "흔한 오해"
    맵에서 키를 빠르게 찾아도 리스트에서 제거할 때 앞 노드를 검색하면 시간이 선형으로 늘어난다. 이중 연결 리스트는 찾은 노드에서 양쪽 이웃으로 바로 이동할 수 있다.

## 이론 3. 비용, 용량과 언어별 구현

해시·동등성 비교를 상수 비용으로 보고 충돌이 잘 분산되는 조건에서 `get`의 평균 비용은 `O(1)`이다. `put`도 해시 맵의 크기 조정 비용을 여러 삽입에 나누면 평균적으로 분할 상환 `O(1)`이다. 링크 변경은 고정된 개수의 대입으로 끝난다. 정수 용량이 `c`면 캐시 상태는 `O(c + 1)` 공간을 쓴다. 용량 0이면 삽입을 건너뛰고 모든 조회가 실패하며, 용량 1에서 새로운 키를 넣으면 직전 키가 퇴출된다. 음수 용량은 `ValueError`다.

| 언어 | 맵과 사용 순서 구성 |
|---|---|
| Python | 예제는 `dict`와 노드 참조를 결합한다. `OrderedDict.move_to_end`와 `popitem(last=False)`로 같은 정책을 표현할 수도 있다. |
| C17 | 표준 라이브러리에 범용 해시 맵이 없어 별도로 구현할 수 있다. 노드 포인터를 맵에 넣으면 퇴출 때 양쪽 구조에서 먼저 제거하고 노드를 해제한다. |
| C++20 | `std::unordered_map<Key, list_iterator>`와 `std::list`를 결합한다. 같은 리스트에서 단일 노드를 `splice`로 옮기면 그 노드를 가리키는 반복자를 유지할 수 있다. |
| Rust | `HashMap<K, usize>`와 인덱스로 연결한 `Vec` 슬롯을 결합할 수 있다. 퇴출된 슬롯을 재사용하려면 맵과 양쪽 링크에서 이전 항목을 제거한 뒤 슬롯을 돌려놓는다. |

!!! warning "흔한 오해"
    `None`도 저장할 수 있다. 조회 결과가 `None`인 경우는 성공이며, 키가 없을 때는 `KeyError`로 구분한다. 예제의 `get`은 기존 사용 순서를 바꾸므로 읽기 호출끼리도 동시 접근을 허용하려면 별도의 동기화가 필요하다.

## 예시 따라가기

저장소 루트에서 `python3 examples/data-structures/lru-cache/demo.py`를 실행한다. 맵에서 찾은 뒤 링크를 변경하는 두 경로인 조회 성공과 기존 키 갱신에 주목한다. 이 예제는 명시적으로 값을 저장하는 키-값 캐시이고, 표준 라이브러리의 `functools.lru_cache`는 함수 호출 결과를 재사용하는 데 쓰인다.

```python
--8<-- "examples/data-structures/lru-cache/demo.py"
```

```text
--8<-- "examples/data-structures/lru-cache/demo.expected"
```

## 직접 해 보기

1. `keys_oldest_first`에서 사용 순서가 오래된 키부터 나열한다. 비어 있으면 빈 리스트다.
2. `peek`에서 키의 값을 돌려주되 사용 순서를 바꾸지 않는다. 키가 없으면 `get`과 같이 `KeyError`를 낸다.
3. `discard`에서 지정한 키가 있으면 제거하고 `True`를 돌려준다. 없으면 `False`이고 남은 키의 상대 순서는 유지한다.

```python
--8<-- "examples/data-structures/lru-cache/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. `_root.next`부터 다음 링크를 따라가며 키를 모은다. `is`로 같은 객체인지 확인해 센티널에 도착하면 멈춘다.
    2. 맵에서 노드를 직접 꺼내 값만 읽는다. `_touch`를 호출하지 않으므로 오래된 키를 미리 보아도 다음 퇴출 후보는 그대로다.
    3. `pop(key, None)`으로 맵에서 노드를 꺼낸다. 맵에 저장되는 것은 노드 객체다. 캐시 값이 `None`이어도 노드를 얻으면 링크를 끊고 `True`를 반환한다.

    ```python
    --8<-- "examples/data-structures/lru-cache/practice_solution.py"
    ```

    ```text
    --8<-- "examples/data-structures/lru-cache/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 14강 복습 · [3, 3)의 구간 합은?"
    3은 배열 길이 이하라고 가정한다.

    ??? success "정답과 해설"
        **0**이다. 반열린 구간의 시작과 끝이 같고, 0은 덧셈의 항등원이다.

??? question "Q2. 용량 2에서 a, b를 넣고 a를 읽은 뒤 c를 넣으면 어느 키를 퇴출하는가?"
    조회 성공은 사용 순서를 갱신한다.

    ??? success "정답과 해설"
        **b**다. a를 읽고 나면 b가 가장 오래된 항목이다.

??? question "Q3. 캐시가 가득 찬 상태에서 기존 키를 갱신하면 무엇이 달라지는가?"
    `put`으로 이미 저장된 키에 새 값을 넣는다.

    ??? success "정답과 해설"
        **값과 최신 사용 위치**가 바뀐다. 보관한 키 수는 그대로여서 다른 항목을 퇴출할 필요가 없다.

??? question "Q4. 용량 0과 1에서 a를 넣고 이어 b를 넣으면 무엇이 남는가?"
    두 삽입 사이에 조회는 없다.

    ??? success "정답과 해설"
        **용량 0에서는 아무 항목도 남지 않고, 용량 1에서는 b만 남는다.** 첫 경우는 삽입 자체를 건너뛰고, 둘째 경우는 한도를 넘은 뒤 a를 제거한다.

??? question "Q5. 저장한 None과 찾지 못한 키를 어떻게 구분하는가?"
    `get`의 반환값과 예외를 함께 생각한다.

    ??? success "정답과 해설"
        **저장한 항목은 `None`을 반환하고, 미등록 키는 `KeyError`가 난다.** `None`을 담은 노드도 성공적으로 조회하면 최신 위치로 옮긴다.

## 한 장 요약

- 키를 찾을 때는 해시 맵을, 사용 순서를 고칠 때는 앞뒤 링크를 이용한다.
- 조회 성공과 기존 키 갱신은 노드를 최신 위치로 옮긴다.
- 새 키를 넣어 용량을 넘기면 가장 오래된 노드를 맵과 리스트 양쪽에서 제거한다.
- 빈 상태와 마지막 노드 삭제 뒤 센티널의 두 링크가 자기 자신을 가리키는지 확인한다.

[14강 구간 질의와 세그먼트 트리](segment-tree-range-sums.md) · [자료구조 학습 경로](index.md) · [알고리즘 학습 경로](../algorithms/index.md)

## 더 읽기

- [Python 표준 문서 · OrderedDict 재배치와 LRU 예제](https://docs.python.org/3.13/library/collections.html#ordereddict-objects)
- [Python 표준 문서 · functools.lru_cache](https://docs.python.org/3.13/library/functools.html#functools.lru_cache)
- [ISO C 작업반 WG14 · C17 표준 발행 정보](https://www.open-std.org/jtc1/sc22/wg14/www/projects)
- [C++20 작업 초안 N4861 · list 연산과 splice](https://timsong-cpp.github.io/cppwp/n4861/list.ops)
- [Rust 표준 라이브러리 · HashMap](https://doc.rust-lang.org/std/collections/struct.HashMap.html)
