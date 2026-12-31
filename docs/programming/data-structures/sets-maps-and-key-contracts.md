# 07. 집합·맵과 키 계약

예상 소요 50분 · 선행 지식 [06강 해시 테이블](hash-tables-and-load-factor.md)과 [Python 딕셔너리·집합](../python/dicts-and-sets.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    집합과 맵을 고르기 전에 어떤 키를 같은 것으로 볼지, 조회 결과를 어떤 순서로 읽을지 정한다.

## 이번 강의의 목표

- 집합의 포함 검사와 맵의 키·값 조회를 구별한다.
- 키의 동등성과 해시가 만족해야 하는 조건을 설명한다.
- 삽입 순서와 정렬 순서 중 필요한 계약을 고른다.

## 먼저 예측해 보기

~~~python
items = {"pear": 1, "plum": None}
items["pear"] = 2
print(list(items))
del items["pear"]
items["pear"] = 3
print(list(items))
~~~

값을 덮어쓸 때와 키를 지웠다가 다시 넣을 때 순서는 각각 어떻게 바뀔까?

## 이론 1. 포함 여부와 키별 값

집합(set)은 원소가 들어 있는지 답한다. 같은 원소를 두 번 추가해도 집합의 원소 수는 늘지 않는다. 맵(map)은 각 키에 값 하나를 연결한다. 같은 키를 다시 저장할 때 값을 교체할지, 먼저 저장한 값을 유지할지, 두 값을 합칠지는 사용하는 연산에 달려 있다. 이 강의의 품목 목록은 마지막 값을 저장한다.

| 질문 | Python에서 쓰는 구조 |
|---|---|
| 이미 처리한 품목인가? | 집합에서 `key in seen`을 검사한다. |
| 이 품목에 기록된 값은 무엇인가? | 맵 `items[key]`에서 찾는다. 누락이면 `KeyError`가 발생한다. |
| 값이 비어 있는가, 키가 누락되었는가? | `key in items`로 키 존재를 확인하고 값을 확인한다. |

빈 값 `None`을 저장할 수 있다면 `items.get(key)`만으로는 누락을 구별할 수 없다. 존재 여부가 결과에 필요할 때는 값과 별도로 전달한다.

!!! warning "흔한 오해"
    맵에서 `in`은 키의 포함 여부를 확인한다. 연결된 값들 중 하나가 있는지 검사하는 연산은 별개다.

## 이론 2. 어떤 두 키를 같다고 할 것인가

이 예제는 앞뒤 공백을 제거하고 `casefold()`를 적용한 문자열을 키로 정한다. `casefold()`는 대소문자 차이를 무시하는 문자열 비교에 쓰인다. 이 정책은 공백과 대소문자를 의미 있게 보존해야 하는 품목 코드에는 맞지 않을 수 있다.

| 단계 | 입력 표기와 값 | 정규화 키 | 맵의 순서와 값 | 값이 바뀐 키 집합 |
|---|---|---|---|---|
| 0 | 없음 | · | 빈 상태 | 빈 상태 |
| 1 | `" Pear "`, `"ripe"` | `pear` | `pear → ripe` | 빈 상태 |
| 2 | `"PLUM"`, `None` | `plum` | `pear → ripe`, `plum → None` | 빈 상태 |
| 3 | `"pear"`, `"green"` | `pear` | `pear → green`, `plum → None` | `pear` |

해시 기반 집합과 맵에서는 두 키가 동등하면 해시값도 같아야 한다. 해시가 같아도 서로 다른 키일 수 있다. 키 비교나 해시에 사용하는 상태를 저장 중에 바꾸면, 다음 조회에서 다른 버킷을 찾거나 예전과 다른 후보를 동등하다고 판정할 수 있다. Python의 리스트는 해시할 수 없으며, 튜플은 구성 원소가 모두 해시 가능할 때 해시할 수 있다. 예제는 정규화한 불변 문자열을 키로 쓴다.

!!! warning "흔한 오해"
    대소문자를 무시한 키에서 `"Straße"`와 `"STRASSE"`는 같은 키가 된다. 원본 표기를 표시하려면 값이나 별도 결과에 보관한다.

## 이론 3. 순회 순서와 정렬 비교자

삽입 순서는 입력 이력을 따르고, 정렬 순서는 현재 키의 비교 규칙을 따른다. Python `dict`는 키 삽입 순서를 보장한다. 기존 키의 값을 바꾸면 위치가 유지되고, 지웠다가 다시 삽입하면 끝에 간다. `set` 순회에는 삽입 순서나 정렬 순서가 보장되지 않는다. 일관된 표시 순서가 필요하면 비교 가능한 키를 `sorted`로 정렬한다. 이 방법은 조회마다 정렬하지 않고 표시 직전에 적용할 수 있다.

| 언어 | 키 계약과 순회 선택 |
|---|---|
| Python | `set`·`dict`는 해시 가능한 키를 쓴다. `dict`의 삽입 순서와 `sorted`의 키 순서를 구별한다. |
| C17 | 표준 집합·맵이 없다. 배열 기반 구현이라면 `qsort`와 `bsearch`에 일관된 비교 규칙을 적용할 수 있다. |
| C++20 | `unordered_set`·`unordered_map`은 키 동등성에 맞는 해시를 사용하며 순회 순서가 지정되지 않는다. `set`·`map`은 엄격 약순서 비교자를 사용한다. 양방향 비교가 모두 거짓이면 키가 동등하다. |
| Rust | `HashSet`·`HashMap`에서 동등한 키는 같은 해시값을 가져야 한다. `BTreeSet`·`BTreeMap`은 `Ord`에 따라 키를 순회하며, 비교 결과 `Equal`은 `Eq`의 동등성과 일치해야 한다. |

정렬 기반 컨테이너에서 대소문자를 무시하는 비교자를 사용하면, 대소문자만 다른 두 표기는 정렬상 같은 키가 될 수 있다. 고유 키의 의미를 바꾸는 결정이므로 저장 규칙과 함께 문서화한다.

!!! warning "흔한 오해"
    사전에서 `list(items)`가 매번 같은 결과를 주더라도 그 결과가 알파벳순이라는 보장은 없다.

## 예시 따라가기

맵에서 값이 바뀐 기존 키만 집합에 기록한다. `plum`에는 `None`이 연결되어 있고 `apple`은 존재하지 않는다.

저장소 루트에서 `python3 examples/data-structures/sets-maps-and-key-contracts/demo.py`를 실행한다.

```python
--8<-- "examples/data-structures/sets-maps-and-key-contracts/demo.py"
```

```text
--8<-- "examples/data-structures/sets-maps-and-key-contracts/demo.expected"
```

## 직접 해 보기

1. `unique_labels`에서 앞뒤 공백 제거와 `casefold()`로 중복을 판정한다. 각 키의 첫 원본 표기를 입력 순서대로 반환한다.
2. `lookup`은 정규화된 키를 가진 맵을 받아 `(키가 있는가, 값)`을 반환한다. 누락 키의 두 번째 값은 `None`이다.
3. 문자열 키와 정수 값이 있는 맵을 받아 `(키, 값)` 행을 값의 오름차순으로 정렬한다. 값이 같으면 키의 오름차순을 적용한다.

```python
--8<-- "examples/data-structures/sets-maps-and-key-contracts/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. 집합에는 비교용 키를 넣고, 출력 목록에는 원본 문자열을 넣는다. 입력이 비어 있으면 새 목록도 비어 있다.
    2. `in`은 존재 여부를, `get`은 값을 구한다. `(True, None)`으로 저장된 빈 값을 표현한다.
    3. 정렬 키로 `(값, 키)`를 반환하면 먼저 값으로 비교한다. 두 값이 같을 때만 키로 순서를 정한다.

    ```python
    --8<-- "examples/data-structures/sets-maps-and-key-contracts/practice_solution.py"
    ```

    ```text
    --8<-- "examples/data-structures/sets-maps-and-key-contracts/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 06강 복습 · 같은 버킷의 키는 항상 동등한가?"
    버킷이 네 개인 표에서 정수 1과 5를 생각한다.

    ??? success "정답과 해설"
        **아니다**. 버킷 번호는 같지만 두 키는 동등성 검사에서 구별된다.

??? question "Q2. 두 해시 가능한 키가 동등하면 어떤 조건이 필요한가?"
    해시 기반 컨테이너에서 한 키로 다른 키의 항목을 찾을 수 있어야 한다.

    ??? success "정답과 해설"
        **같은 해시값을 가져야 한다**. 그래야 동등한 키의 탐색이 같은 후보 위치에서 시작한다.

??? question "Q3. 값으로 None을 저장하는 맵에서 키가 있는지 확인하려면?"
    A) `len(key)`  B) `key in items`  C) `bool(items.get(key))`  D) `items.get(key) is None`

    ??? success "정답과 해설"
        **B**. `in`은 값과 무관하게 키의 존재를 검사한다.

??? question "Q4. 사전에서 첫 번째 키를 지웠다가 다시 넣으면 어디에 있는가?"
    정렬하지 않고 키를 순회한다.

    ??? success "정답과 해설"
        **맨 뒤**. 삭제 뒤의 새 삽입이므로 새 위치를 얻는다.

??? question "Q5. 같은 점수의 행을 이름으로 정렬하려면 어떤 정렬 키가 필요한가?"
    점수가 우선이며 둘 다 오름차순이다.

    ??? success "정답과 해설"
        **`(점수, 이름)`**. 튜플 비교는 첫 항목이 같을 때 두 번째 항목을 비교한다.

## 한 장 요약

- 집합은 포함 여부, 맵은 키별 값을 관리한다.
- 같은 키의 정의를 먼저 정하고 입력에 일관되게 적용한다.
- 동등한 키의 해시값과 해시에 쓰이는 상태를 확인한다.
- 누락 키는 저장된 `None`과 구분한다.
- 순회할 때 삽입 순서, 키 정렬 순서, 별도 표시 순서 중 필요한 것을 선택한다.

다음 [08강 힙과 우선순위 큐](heaps-and-priority-queues.md)에서는 한 번에 가장 앞선 작업을 골라낸다.

## 더 읽기

- [Python 언어 레퍼런스 · `__hash__`](https://docs.python.org/3.13/reference/datamodel.html#object.__hash__)
- [Python 내장 타입 · dict](https://docs.python.org/3.13/library/stdtypes.html#mapping-types-dict)
- [C++20 작업 초안 N4861 · 연관 컨테이너 요구 사항](https://timsong-cpp.github.io/cppwp/n4861/associative.reqmts)
- [Rust 표준 라이브러리 · 컬렉션 선택](https://doc.rust-lang.org/std/collections/index.html)
