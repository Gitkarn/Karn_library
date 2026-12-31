# 03. 연결 리스트와 경계

예상 소요 50분 · 선행 지식 [02강 배열](arrays-and-amortized-analysis.md)과 [Python 클래스](../python-intermediate/classes-and-methods.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    노드를 추가·삭제할 때 잃으면 안 되는 링크를 먼저 보존하고, 빈 상태와 첫·끝 위치에서 시작점이 맞는지 확인한다.

## 이번 강의의 목표

- 단일 연결 리스트를 따라가며 각 노드와 종료 조건을 설명한다.
- 삭제 지점을 찾는 비용과 링크를 다시 잇는 비용을 구분한다.
- 빈 목록·노드 하나·첫 노드·끝 노드를 검증한다.

## 먼저 예측해 보기

~~~python
values = ["A", "B", "C"]
values.remove("A")
print(values)
~~~

동일한 값들을 노드 세 개로 연결했다면 어디를 바꿔야 A가 순회에서 빠질까? A 뒤에 B가 하나도 없는 경우도 예상한다.

## 이론 1. 노드·시작점·끝 표시

단일 연결 리스트의 노드는 데이터와 다음 노드에 대한 참조를 담는다. 외부에서 접근할 수 있는 첫 노드를 `head`라고 한다. 빈 리스트의 `head`는 `None`이다. 하나 이상이면 마지막 노드의 다음 참조가 `None`이고, `head`부터 다음 참조를 따라가면 모든 노드를 한 번씩 방문한 뒤 끝난다. 이것이 여기서 유지할 구조 불변식이다.

~~~text
빈 상태   head → None
한 노드   head → [A | next] → None
세 노드   head → [A | next] → [B | next] → [C | next] → None
~~~

중간 노드가 다른 곳에서 따로 참조되고 있어도 `head`를 기준으로 도달 가능한 노드만 목록에 속한다. `None` 값이 담긴 노드도 존재할 수 있다. 그러므로 순회를 끝낼 때는 값이 `None`인지보다 현재 노드 자체가 `None`인지 확인한다.

!!! warning "흔한 오해"
    인덱스 10을 안다고 해서 10번째 슬롯의 주소를 계산할 수는 없다. 별도의 색인이 없다면 첫 노드에서 링크를 차례대로 따라야 한다.

## 이론 2. 연결을 바꾸는 순서와 삭제 분기

A 뒤에 B를 삽입하는 상황을 보자. A의 기존 다음 노드 C를 먼저 B에 연결하고, 그 다음에 A의 다음을 B로 바꾼다. 순서를 뒤집어 덮어쓴 링크에서 C를 다시 얻으려 하면 B 자신을 가리키는 순환이 생길 수 있다.

~~~text
1. 이전             head → A → C → None
2. 새 노드 준비                 B ↗
3. 연결 교체        head → A → B → C → None
4. B 삭제           head → A ────→ C → None
~~~

삭제할 노드의 이전 노드를 알고 있으면 이전 노드의 `next`를 삭제 대상의 `next`로 바꾼다. 대상이 첫 노드라면 이전 노드 대신 `head`를 바꾼다. 끝 노드를 지울 때 새 링크는 `None`이며, 유일한 노드를 지우면 `head`도 `None`이 된다. 값을 찾아 첫 일치만 지우는 실습은 순회 중 `previous`와 `current`를 함께 유지한다.

| 연산 | 이 예제의 단일 연결 리스트 비용 |
|---|---|
| 앞 삽입·앞 삭제 | `Θ(1)` |
| 이전 노드가 이미 주어진 연결 교체 | `Θ(1)` |
| 값 탐색 또는 마지막까지 순회 | 최악 `Θ(n)` |
| 꼬리 참조 없이 끝에 추가 | 최악 `Θ(n)` |

!!! warning "흔한 오해"
    삭제 후 연결 교체가 상수 시간이어도 삭제할 값을 찾는 작업은 남는다. 꼬리 참조를 따로 유지해도 단일 연결 리스트에서 끝 노드의 이전 노드를 바로 찾을 수 있는 것은 아니다.

## 이론 3. 언어마다 달라지는 노드의 수명

| 언어 | 노드와 자원 관리 |
|---|---|
| Python | 노드 객체를 참조로 연결한다. 목록에서 링크를 끊어도 다른 곳에서 참조 중이면 해당 객체에 접근할 수 있다. |
| C17 | [구조체](../c/structs.md) 포인터로 연결한다. 동적 할당했다면 다음 노드를 읽고 링크를 갱신한 뒤 제거한 노드를 해제한다. 해제 후 포인터 역참조는 허용되지 않는다. |
| C++20 | [스마트 포인터](../cpp/smart-pointers.md)의 `std::unique_ptr`로 단일 소유 연결을 모델링하거나 표준 `std::forward_list`를 사용한다. `erase_after`에는 대상의 바로 앞 반복자가 필요하다. |
| Rust | [Box](../rust-intermediate/box.md)에 소개된 `Option<Box<Node>>`로 다음 노드의 유무와 단일 소유를 나타낼 수 있다. 표준 `LinkedList`는 이중 연결 리스트다. |

노드마다 링크를 저장하는 추가 공간이 필요하다. 노드가 메모리에 흩어지는 구현은 전체를 순회할 때 연속 배열보다 데이터 지역성이 낮을 수 있다. 선택할 때 표의 차수와 실제 접근 패턴을 함께 본다.

!!! warning "흔한 오해"
    Python에서 참조를 다시 잇는 예제를 C에서 그대로 읽으면 해제 책임을 놓칠 수 있다. 연결 계약과 각 언어의 자원 수명 규칙을 따로 확인한다.

## 예시 따라가기

`as_list`는 노드를 배열로 변환해 도달 순서를 보여 준다. 첫 세 줄을 비교하면서 C가 삽입 뒤에도 남아 있는지 확인한다. 마지막 줄은 `head`가 `None`이면 순회가 시작되지 않음을 보여 준다.

저장소 루트에서 `python3 examples/data-structures/linked-lists-and-boundaries/demo.py`를 실행한다.

```python
--8<-- "examples/data-structures/linked-lists-and-boundaries/demo.py"
```

```text
--8<-- "examples/data-structures/linked-lists-and-boundaries/demo.expected"
```

## 직접 해 보기

1. `push_front`는 새 노드를 만들고 새 `head`를 반환한다.
2. `pop_front`는 `(새 head, 제거한 값)`을 반환한다. 빈 입력은 `IndexError`로 보고한다.
3. `remove_first`는 첫 일치 노드만 지운다. 일치하지 않으면 같은 `head`를 돌려준다.

```python
--8<-- "examples/data-structures/linked-lists-and-boundaries/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. 새 노드의 `next`를 이전 `head`로 지정한다. 빈 리스트도 이 대입으로 처리된다.
    2. 첫 노드의 `next`를 새 시작점으로 쓴다. 노드 하나뿐이면 새 시작점은 `None`이다.
    3. `previous`가 없으면 현재 노드가 첫 노드다. 그 경우 새 시작점을 반환하고, 나머지는 `previous.next`만 바꾼다.

    ```python
    --8<-- "examples/data-structures/linked-lists-and-boundaries/practice_solution.py"
    ```

    ```text
    --8<-- "examples/data-structures/linked-lists-and-boundaries/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 02강 복습 · 배열에서 가운데 삽입의 비용은?"
    길이 `n`이고 여유 용량은 있지만 인덱스 1에 넣어야 한다.

    ??? success "정답과 해설"
        **`n - 1`개 이동**. 이번 강의의 연결 방식은 이전 노드를 안다면 링크만 바꿀 수 있다.

??? question "Q2. 노드 하나를 삭제하면 head는?"
    유일한 노드의 다음 참조는 `None`이다.

    ??? success "정답과 해설"
        **`None`**. 새 시작점은 삭제된 노드의 다음 참조다.

??? question "Q3. 머리를 잃으면 어떻게 되는가?"
    A → B → C에서 `head = head.next`를 한다.

    ??? success "정답과 해설"
        **B → C만 목록에서 도달 가능하다**. A가 다른 변수에 참조되어도 이 목록의 시작은 B다.

??? question "Q4. 첫 번째 일치만 삭제하면 어떤 값이 남는가?"
    `A → B → B → C`에서 값 B를 삭제한다.

    ??? success "정답과 해설"
        **`A → B → C`**. 첫 B를 건너뛰고 비교를 중단한다.

??? question "Q5. 끝 노드 삭제 뒤 무엇을 검사해야 하나?"
    A → C에서 C를 삭제한다.

    ??? success "정답과 해설"
        **A의 다음이 `None`인지 확인한다**. A는 여전히 첫 노드다.

## 한 장 요약

- `head`와 각 노드의 다음 링크가 도달 가능한 목록을 정한다.
- 빈 상태와 끝을 `None`으로 표시한다.
- 다음 링크를 잃기 전에 새 노드에서 이어 준다.
- 첫 노드를 지울 때는 호출자에게 새 `head`를 돌려준다.
- 위치 탐색과 링크 교체의 비용을 따로 계산한다.

다음은 [04강 스택과 괄호 검사](stacks-and-bracket-matching.md)다.

## 더 읽기

- [MIT OpenCourseWare · 알고리즘 입문 강의 노트](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/lecture-notes/)
- [C++20 작업 초안 N4861 · forward_list](https://timsong-cpp.github.io/cppwp/n4861/forwardlist)
- [Rust 표준 라이브러리 · LinkedList](https://doc.rust-lang.org/std/collections/struct.LinkedList.html)
