# 05. 병합 정렬과 분할 정복

예상 소요 55분 · 선행 지식 [03강 재귀와 호출 스택](recursion-and-call-stack.md), [04강 삽입 정렬과 안정성](insertion-sort-and-stability.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    양쪽을 먼저 정렬한 뒤 작은 선두부터 꺼낸다. 동률에서 왼쪽을 택하면 원래 순서를 보존한다.

## 이번 강의의 목표

- 분할·정복·결합을 반열린 구간으로 추적한다.
- 병합의 정렬 상태와 동률 순서를 불변식으로 설명한다.
- 재귀 단계 수와 한 단계의 복사 비용을 나누어 계산한다.

## 먼저 예측해 보기

입력은 `[3A, 1B, 3C, 2D]`다. 숫자만 키로 삼아 두 반쪽을 따로 정렬한 뒤 결합한다. 서로 다른 반쪽에 있는 3A와 3C 중 누가 먼저 나와야 할까?

## 이론 1. 반으로 나누고 정렬한 뒤 결합하기

`merge_sort(items, key)`는 리스트를 받아 키의 비내림차순인 새 리스트를 반환한다. 입력은 바꾸지 않는다. 키는 일관된 순서로 비교할 수 있고 정렬 중 바뀌지 않는다고 가정한다. 길이 0과 1에서는 정렬된 복사본을 바로 반환한다. 길이 `n ≥ 2`에서는 가운데 인덱스 `mid = n // 2`를 기준으로 `[0, mid)`와 `[mid, n)`로 나눈다. 양쪽 모두 비어 있지 않고 `n`보다 작으므로 재귀는 끝난다.

~~~text
분할        [3A 1B 3C 2D]
             /          \
         [3A 1B]      [3C 2D]
          /   \        /   \
        [3A] [1B]    [3C] [2D]
정복     [1B 3A]      [2D 3C]
결합        [1B 2D 3A 3C]
~~~

!!! warning "흔한 오해"
    병합의 두 입력은 같은 키 기준으로 정렬되어 있어야 한다. 왼쪽 `[3, 1]`과 오른쪽 `[2]`를 선두만 비교해 병합하면 `[2, 3, 1]`이 나온다.

## 이론 2. 두 선두 중 하나를 꺼내기

`i`, `j` 앞의 원소는 모두 출력으로 옮겼고, 출력은 지금까지 고른 원소를 정렬된 순서로 담고 있다. 처음에는 세 구간이 모두 비어 있다. 각 리스트에서 아직 꺼내지 않은 최솟값은 선두이므로 두 선두 중 작은 값이 전체 남은 원소의 최솟값이다. 고른 쪽의 인덱스만 한 칸 올리면 불변식을 유지하고 미처리 원소가 하나 줄어든다. 한쪽이 비면 다른 쪽의 나머지를 그대로 덧붙인다. 출력은 두 입력의 모든 원소를 정확히 한 번 담는다.

~~~text
왼쪽 남은 값    오른쪽 남은 값    지금까지 출력
  1B 3A           2D 3C             []
     3A           2D 3C             1B
     3A              3C             1B 2D
     []              3C             1B 2D 3A
     []              []             1B 2D 3A 3C
~~~

왼쪽 반쪽의 모든 원소는 원본에서 오른쪽 반쪽보다 앞선다. 오른쪽 키가 엄격히 작을 때만 오른쪽을 고르면, 양쪽에 같은 키가 있을 때 왼쪽 동률을 소진한 뒤 오른쪽 동률을 꺼낸다. 각 반쪽의 동률 순서도 선두부터 꺼내며 유지한다. 길이 0과 1에서 성립하는 안정성이 같은 결합 규칙을 통해 더 큰 구간까지 이어진다.

!!! warning "흔한 오해"
    `left_key < right_key`일 때만 왼쪽을 택하고 나머지를 오른쪽으로 보내면 키가 같은 `[3A]`와 `[3C]`가 `[3C, 3A]`로 합쳐진다.

## 이론 3. 시간과 보조 공간

크기가 `m`인 결합에서는 원소마다 한 번씩 결과에 추가하므로 `Θ(m)`이다. 재귀의 각 깊이에서 구간들이 겹치지 않아 슬라이스 복사와 병합의 비용 합은 `O(n)`이다. 깊이는 `Θ(log n)`이고, `⌊log₂ n⌋`개 깊이의 결합 단계에서 매번 전체 원소를 출력으로 옮기므로 `n ≥ 2`의 시간은 `Θ(n log n)`이다. 이미 정렬된 입력에도 같은 분할과 복사를 수행한다.

활성 호출마다 만드는 리스트의 크기는 해당 구간 크기에 비례한다. 동시에 살아 있는 구간의 크기는 가장 긴 호출 경로를 따라 기하급수적으로 줄어서, 결과 리스트를 빼더라도 최대 임시 공간은 `Θ(n)`이다. 호출 스택만 세면 `Θ(log n)`이다.

!!! warning "흔한 오해"
    전체 누적 복사량 `Θ(n log n)`에는 이미 해제된 리스트도 포함된다. 최대 공간을 셀 때는 동시에 살아 있는 리스트만 합한다.

| 언어 | 병합 또는 안정 정렬 |
|---|---|
| Python | `sorted(..., key=...)`와 `list.sort(key=...)`는 안정성을 보장한다. 이 예제는 병합 규칙을 드러내기 위해 두 구간을 직접 복사한다. |
| C17 | `qsort`에는 동률 순서 보장이 없다. 직접 병합할 때는 두 입력의 길이와 출력 버퍼 용량을 함께 관리한다. |
| C++20 | `std::merge`는 두 정렬 범위를 출력 범위에 안정적으로 병합한다. 전체 입력을 안정 정렬할 때는 `std::stable_sort`를 쓸 수 있다. |
| Rust | `slice::sort_by_key`는 안정 정렬이다. 직접 구현할 때는 슬라이스로 구간을 빌리고 별도의 `Vec`에 결과를 담을 수 있다. |

## 예시 따라가기

저장소 루트에서 실행한다. 출력에서 두 반쪽에 있던 3A와 3C가 입력 순서대로 남는지, 원본은 보존되는지 확인한다.

```bash
python3 examples/algorithms/merge-sort-and-divide-and-conquer/demo.py
```

```python
--8<-- "examples/algorithms/merge-sort-and-divide-and-conquer/demo.py"
```

```text
--8<-- "examples/algorithms/merge-sort-and-divide-and-conquer/demo.expected"
```

## 직접 해 보기

1. 점수 내림차순으로 정렬된 두 레코드 리스트를 `merge_descending`으로 안정 병합한다. 동률에서 왼쪽 레코드가 앞선다.
2. `sort_by_score`로 점수 오름차순의 새 리스트를 만든다. 빈 입력과 입력의 동률 순서도 확인한다.
3. 오름차순 정수 리스트 두 개에서 `cross_inversions`를 구현한다. 왼쪽 값이 오른쪽 값보다 큰 쌍만 세고 동률은 제외한다.

```python
--8<-- "examples/algorithms/merge-sort-and-divide-and-conquer/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. 점수의 음수를 키로 쓰면 내림차순으로 정렬된 각 입력이 변환된 키의 오름차순이다. 동률에서는 기존 병합 규칙이 그대로 적용된다.
    2. 레코드의 첫 필드를 키로 전달한다. 길이 0과 1에서도 새 리스트를 반환하고, 같은 점수의 이름은 비교에 쓰지 않는다.
    3. 왼쪽 값을 작은 순서로 순회한다. 오른쪽에서 현재 값 미만인 접두 구간의 길이 `j`가 이 값과 만드는 역전 수다. 왼쪽 값이 감소하지 않으므로 `j`를 되돌리지 않고 `O(m + n)`에 센다.

    ```python
    --8<-- "examples/algorithms/merge-sort-and-divide-and-conquer/practice_solution.py"
    ```

    ```text
    --8<-- "examples/algorithms/merge-sort-and-divide-and-conquer/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 04강 복습 · 삽입 정렬이 키가 같은 레코드를 밀지 않는 이유는?"
    새 레코드는 입력에서 앞선 동률보다 뒤에 있다.

    ??? success "정답과 해설"
        **동률의 원래 상대 순서를 지키기 위해서다.** 새 레코드는 접두 구간의 기존 동률 뒤에 들어간다.

??? question "Q2. 길이 5인 구간을 첫 호출에서 어떻게 나누는가?"
    ??? success "정답과 해설"
        **`[0, 2)`와 `[2, 5)`**다. 두 구간이 전체를 한 번씩 덮고 각각 더 작다.

??? question "Q3. [1A, 2B]와 [2C, 4D]의 안정 병합 결과는?"
    숫자만 비교한다.

    ??? success "정답과 해설"
        **`[1A, 2B, 2C, 4D]`**다. 먼저 1A를 꺼내고, 동률에서 왼쪽의 2B를 고른다.

??? question "Q4. 오른쪽에 값이 남아 있는데 왼쪽이 비었다. 무엇을 하는가?"
    ??? success "정답과 해설"
        **오른쪽의 남은 값을 순서대로 붙인다.** 같은 키로 이미 정렬되어 있고, 마지막에 출력한 값보다 작은 미처리 값은 없다.

??? question "Q5. 이 구현은 정렬된 리스트에서도 어떤 시간과 최대 임시 공간을 쓰는가?"
    ??? success "정답과 해설"
        **시간 `Θ(n log n)`, 최대 임시 공간 `Θ(n)`**이다. 입력의 정렬 상태와 관계없이 분할과 복사가 일어나며 호출 스택만의 깊이는 `Θ(log n)`이다.

실행으로 확인할 수 있는 답과 추가 경계는 저장소 루트에서 `python3 examples/algorithms/merge-sort-and-divide-and-conquer/quiz_check.py`로 검사한다.

## 한 장 요약

- 두 반쪽을 더 작은 같은 문제로 풀고 정렬된 결과를 병합한다.
- 두 미처리 선두 중 작은 키를 골라 출력의 정렬 상태를 보존한다.
- 동률에서 왼쪽을 우선해야 경계를 가로지르는 동률의 순서를 지킨다.
- 단계당 선형 작업에 로그 깊이가 곱해지며 최대 임시 공간은 선형이다.

[04강 삽입 정렬과 안정성](insertion-sort-and-stability.md) · [알고리즘 학습 경로](index.md) · [06강 퀵 정렬과 분할](quick-sort-and-partitioning.md)

## 더 읽기

- [MIT OpenCourseWare · 삽입 정렬과 병합 정렬](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/resources/lecture-3-insertion-sort-merge-sort/)
- [Python 3.13 공식 정렬 가이드 · 안정성](https://docs.python.org/3.13/howto/sorting.html#sort-stability-and-complex-sorts)
- [WG14 N2310 · qsort, 7.22.5.2](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n2310.pdf)
- [C++20 작업 초안 N4861 · 안정 병합](https://timsong-cpp.github.io/cppwp/n4861/alg.sorting#alg.merge)
- [Rust 표준 라이브러리 · sort_by_key](https://doc.rust-lang.org/std/primitive.slice.html#method.sort_by_key)
