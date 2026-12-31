# 04. 삽입 정렬과 안정성

예상 소요 55분 · 선행 지식 [01강 불변식](specifications-invariants-and-boundary-tests.md), [03강 재귀와 호출 스택](recursion-and-call-stack.md), [자료구조 02강 배열](../data-structures/arrays-and-amortized-analysis.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    삽입 정렬은 정렬된 접두 구간을 한 칸씩 넓히며, 현재 키보다 큰 값만 밀어 같은 키의 순서를 지킨다.

## 이번 강의의 목표

- 정렬된 부분과 삽입할 원소, 논리적인 빈자리를 구별한다.
- 정렬과 순열 보존을 불변식으로 설명하고 동률의 상대 순서를 검증한다.
- 역전 쌍의 개수로 삽입 정렬의 이동 횟수를 구한다.

## 먼저 예측해 보기

숫자는 정렬 키, 문자는 각 레코드의 이름이다. 숫자만 오름차순으로 정렬하면 3A와 3C는 어떤 순서로 남을까?

~~~text
원래 입력    3A  1B  3C  2D
키만 비교     3   1   3   2
~~~

## 이론 1. 정렬된 접두 구간에 끼워 넣기

`insertion_sort(items, key)`는 키에 따라 리스트를 제자리에서 비내림차순으로 정렬하고 `None`을 반환한다. 예제의 키는 튜플의 첫 값인 정수다. 정렬 중 키 값은 바뀌지 않는다고 가정한다. 바깥 반복의 인덱스 `i`에서 `[0, i)`는 이미 정렬되어 있고 `[i, n)`는 아직 손대지 않은 부분이다. 현재 원소를 임시 변수에 저장하고, 그 앞에서 키가 더 큰 원소를 하나씩 오른쪽에 복사한다.

~~~text
초기                3A | 1B  3C  2D
1B를 끼운 뒤         1B  3A | 3C  2D
3C를 끼운 뒤         1B  3A  3C | 2D
2D 보관, 3C 이동     1B  3A   □  3C
3A 이동              1B   □  3A  3C
2D를 넣은 뒤         1B  2D  3A  3C |
~~~

빈자리 `□`는 실제 리스트의 값이 아니라 **다음에 덮어쓸 위치**다. 이동할수록 인덱스가 작아진다. 빈자리 왼쪽에 더 큰 키가 없거나 맨 앞에 닿으면 임시 원소를 쓴다. 왼쪽은 모두 그 키 이하이고 오른쪽으로 옮긴 부분은 모두 더 크므로 접두 구간의 정렬 상태를 유지한다. 원소의 이동과 임시 저장값 복원으로 순열도 유지된다. 첫 접두 구간은 원소 하나라 이미 정렬되어 있고, 반복이 끝나면 접두 구간이 전체 리스트다. 길이 0과 1에서는 반복이 필요 없다.

!!! warning "흔한 오해"
    값을 임시 변수에 먼저 저장하지 않으면 첫 이동에서 삽입할 원소를 덮어쓴다. 또 `hole > 0`을 먼저 검사해야 왼쪽 끝에서 Python의 음수 인덱싱이 발생하지 않는다.

## 이론 2. 같은 키의 상대 순서 지키기

안정 정렬(stable sort)은 같은 키를 가진 레코드의 상대 순서를 유지한다. 3C를 끼울 때 왼쪽의 3A는 키가 같아서 이동하지 않는다. 나중에 2D를 넣을 때 두 레코드는 오른쪽으로 한 칸씩 이동하면서 서로의 순서를 그대로 지킨다. 매 삽입에서 새 원소는 기존 동률 뒤에 들어가고, 이동한 원소들도 순서를 보존한다. 이 성질이 접두 구간 전체에 이어져 최종 정렬이 안정적이다.

~~~text
같은 키 3의 두 레코드      입력  3A  3C
'더 큰 키'만 이동          결과  3A  3C
'같거나 큰 키'까지 이동    결과  3C  3A
~~~

| 언어 | 안정성이 필요한 정렬 |
|---|---|
| Python | `list.sort(key=...)`와 `sorted(..., key=...)`는 안정성을 보장한다. 예제 구현은 키를 비교할 때 여러 번 호출할 수 있다. |
| C17 | `qsort`는 비교 결과가 같은 원소의 순서를 보장하지 않는다. 직접 안정 구현을 쓰거나 원래 위치를 보조 키로 둘 수 있다. |
| C++20 | `std::stable_sort`는 비교상 동등한 원소의 상대 순서를 보존한다. `std::sort`에는 그 보장이 없다. |
| Rust | 슬라이스의 `sort_by_key`는 안정 정렬이다. `sort_unstable_by_key`는 동률을 재배치할 수 있다. |

!!! warning "흔한 오해"
    Python 튜플을 통째로 비교하면 첫 필드가 같을 때 두 번째 필드도 비교한다. 점수만 정렬 기준이면 예제처럼 정확히 그 필드를 키로 전달한다.

## 이론 3. 역전 쌍과 이동 횟수

역전 쌍은 원래 위치 `i < j`에서 앞쪽 키가 뒤쪽 키보다 큰 쌍이다. `j`의 원소를 삽입할 때 이미 정렬된 접두 구간에서 이 원소보다 큰 키마다 이동을 한 번 수행한다. 따라서 전체 이동 횟수는 입력의 역전 쌍 수 `I`다. 예측 문제에서는 3A와 1B, 3A와 2D, 3C와 2D가 역전 쌍이다.

키 추출·비교·이동을 상수 비용으로 놓으면 각 바깥 반복의 기본 일에 이동 횟수를 더해 `n >= 1`에서 시간이 `Θ(n + I)`다. 이미 정렬되어 있거나 모두 동률이면 `I = 0`이라 선형 시간이다. 키가 모두 다르고 내림차순이면 모든 쌍이 역전되어 `I = n(n - 1)/2`, 시간은 `Θ(n²)`이다. 원소 참조와 인덱스 몇 개만 따로 저장하므로 보조 공간은 `Θ(1)`이다.

!!! warning "흔한 오해"
    이진 탐색으로 끼울 위치를 빨리 골라도, 연속 배열에서 그 뒤의 원소들을 오른쪽으로 옮기는 비용은 든다. 위치를 찾는 비용과 공간을 만드는 비용을 따로 센다.

## 예시 따라가기

저장소 루트에서 실행한다. `lambda record: record[0]`은 첫 필드만 돌려주는 함수이며, 출력에서 3A와 3C의 상대 순서를 확인한다.

```bash
python3 examples/algorithms/insertion-sort-and-stability/demo.py
```

```python
--8<-- "examples/algorithms/insertion-sort-and-stability/demo.py"
```

```text
--8<-- "examples/algorithms/insertion-sort-and-stability/demo.expected"
```

## 직접 해 보기

1. `is_sorted_by_score`에서 인접한 점수가 비내림차순이면 `True`를 반환한다. 원소가 0개나 1개인 입력도 `True`다.
2. `top_first`에서 점수가 큰 레코드부터 담은 새 리스트를 반환한다. 동률 순서와 원본의 내용은 유지한다.
3. `count_inversions`에서 원래 입력의 점수 역전 쌍 수를 구한다. 동률은 세지 않는다.

```python
--8<-- "examples/algorithms/insertion-sort-and-stability/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. 모든 인접 쌍에 `왼쪽 점수 <= 오른쪽 점수`를 적용한다. `all`은 실패한 쌍이 없으면 참이므로 빈 검사 범위에서도 참이다.
    2. 복사본에 삽입 정렬을 적용하되 점수의 음수를 키로 쓴다. 큰 점수가 더 작은 키로 바뀌고, 점수가 같으면 바뀐 키도 같다.
    3. 각 왼쪽 인덱스마다 그보다 큰 오른쪽 인덱스만 방문한다. 점수 비교가 `>`일 때만 세면 중복 집계와 동률을 피한다.

    ```python
    --8<-- "examples/algorithms/insertion-sort-and-stability/practice_solution.py"
    ```

    ```text
    --8<-- "examples/algorithms/insertion-sort-and-stability/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 03강 복습 · 리스트를 한 칸씩 줄이는 재귀 합의 최대 활성 내부 호출 수는?"
    원소가 n개이고 빈 구간까지 내려간다.

    ??? success "정답과 해설"
        **`n + 1`개**다. 빈 구간을 처리하는 호출도 아직 활성인 목록에 포함된다.

??? question "Q2. [3A, 1B, 3C, 2D]를 안정적으로 정렬한 결과는?"
    점수만 키로 사용한다.

    ??? success "정답과 해설"
        **`[1B, 2D, 3A, 3C]`**다. 3A가 3C보다 앞선 입력 순서가 유지된다.

??? question "Q3. 동률까지 오른쪽으로 밀면 [3A, 3C]는 어떻게 되는가?"
    3C를 넣는 단계를 그린다.

    ??? success "정답과 해설"
        **`[3C, 3A]`**가 된다. 접두 구간은 정렬되어 있어도 안정성은 깨진다.

??? question "Q4. [3, 2, 1]의 이동은 몇 번인가?"
    A) 0  B) 1  C) 2  D) 3

    ??? success "정답과 해설"
        **D**. 가능한 세 쌍이 모두 역전이고, 각 쌍마다 한 번씩 밀어 낸다.

??? question "Q5. 키가 같은 레코드만 n개 있으면 시간은?"
    조건 검사와 실제 원소 이동을 구분한다.

    ??? success "정답과 해설"
        **`Θ(n)`**이다. 각 바깥 반복에서 키를 확인하지만 더 큰 원소를 만날 일이 없어 오른쪽 이동은 0회다.

실행으로 확인할 수 있는 답과 추가 경계는 저장소 루트에서 `python3 examples/algorithms/insertion-sort-and-stability/quiz_check.py`로 검사한다.

## 한 장 요약

- 정렬된 접두 구간에 새 원소를 넣어 전체 정렬을 만든다.
- 현재 원소는 이동 전에 보관하고 빈자리 인덱스를 추적한다.
- 같은 키의 상대 순서를 지키려면 엄격히 더 큰 키만 밀어야 한다.
- 이동 수는 역전 쌍의 개수이며 입력이 정렬에 가까울수록 줄어든다.

[03강 재귀·종료 조건·호출 스택](recursion-and-call-stack.md) · [알고리즘 학습 경로](index.md)

[다음 학습 순서](index.md#학습-경로)에서 05강 병합 정렬과 분할 정복의 목표를 확인한다. 05강 이후는 집필 예정이다.

## 더 읽기

- [MIT OpenCourseWare · 삽입 정렬과 병합 정렬](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/resources/lecture-3-insertion-sort-merge-sort/)
- [Python 공식 정렬 가이드 · 안정성](https://docs.python.org/3/howto/sorting.html#sort-stability-and-complex-sorts)
- [WG14 N2310 · qsort, 7.22.5.2](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n2310.pdf)
- [C++20 작업 초안 N4861 · stable_sort](https://timsong-cpp.github.io/cppwp/n4861/alg.sorting#stable.sort)
