# 06. 퀵 정렬과 분할

예상 소요 55분 · 선행 지식 [03강 재귀와 호출 스택](recursion-and-call-stack.md), [05강 병합 정렬](merge-sort-and-divide-and-conquer.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    피벗보다 작은 값, 같은 값, 큰 값을 한 번의 분할에서 가르고 동률 구간을 정렬 대상에서 제외한다.

## 이번 강의의 목표

- 세 방향 분할의 네 구간과 미처리 범위를 추적한다.
- 분할의 종료와 정렬 범위의 축소를 각각 증명한다.
- 분할 균형에 따른 시간과 작은 쪽만 재귀 호출할 때의 스택 공간을 구분한다.

## 먼저 예측해 보기

`[3, 5, 3, 1, 2]`의 첫 값 3을 피벗으로 삼는다. 5를 미처리 구간의 끝값과 바꾸면, 그 자리에 들어온 값을 언제 검사해야 할까?

## 이론 1. 피벗을 기준으로 네 구간 추적하기

`partition(items, lo, hi)`는 정수 리스트의 비어 있지 않은 `[lo, hi)`를 제자리에서 분할한다. 피벗 값은 첫 원소에서 복사해 두고, 구간 밖의 값은 손대지 않는다. 반환값 `(less, greater)`는 동률 범위의 양 끝이다.

~~~text
[lo, less)   [less, scan)   [scan, greater)   [greater, hi)
  피벗 미만     피벗과 같음      아직 미처리         피벗 초과
~~~

처음에는 `less = scan = lo`, `greater = hi`다. 현재 값이 작으면 동률 구간의 첫자리와 바꾼 뒤 `less`와 `scan`을 올린다. 동률 구간이 비어 있으면 같은 자리끼리 바꾼다. 현재 값이 같으면 `scan`만 올린다. 큰 값이면 `greater`를 내리고 그 위치와 바꾼다. 오른쪽에서 들어온 값의 분류는 아직 모르므로 해당 위치를 다음 반복에서 검사한다.

~~~text
단계                  리스트         less  scan  greater
시작                  3 5 3 1 2       0     0       5
3과 같음              3 5 3 1 2       0     1       5
5를 오른쪽으로        3 2 3 1 5       0     1       4
2를 왼쪽으로          2 3 3 1 5       1     2       4
3과 같음              2 3 3 1 5       1     3       4
1을 왼쪽으로          2 1 3 3 5       2     4       4
~~~

교환은 원소를 보존하고, 세 경우 모두 분류된 구간의 조건을 유지한다. 매 반복에서 미처리 길이 `greater - scan`이 정확히 1씩 줄어 0이 되면 종료한다. 원래 구간에서 가져온 피벗과 같은 값이 적어도 하나 있으므로 `less < greater`가 성립한다.

!!! warning "흔한 오해"
    큰 값을 오른쪽으로 보낸 직후 `scan`도 올리면 새로 들어온 값의 분류를 건너뛴다. 위 도식에서는 2가 왼쪽으로 이동할 기회를 잃는다.

## 이론 2. 분할 뒤 정렬과 종료

`quick_sort(items)`는 정수 리스트를 제자리에서 오름차순으로 정렬하며 `None`을 반환한다. 길이 0과 1은 이미 정렬되어 있다. 분할 후 `[less, greater)`는 모두 동률이므로 정렬할 필요가 없다. 왼쪽 `[lo, less)`와 오른쪽 `[greater, hi)`는 동률 범위를 제외해 원래보다 짧고, 각각 정렬하면 미만·동률·초과가 이어져 전체도 정렬된다. 이 증명은 두 범위 중 어느 것을 먼저 처리해도 같다.

예제는 더 작은 쪽만 재귀 호출하고 더 큰 쪽을 같은 호출의 반복으로 처리한다. 작은 쪽 크기는 현재 크기의 절반 이하다. 호출마다 동시에 활성인 재귀 인자의 크기가 절반 이하로 줄어 최대 스택 깊이는 `O(log n)`이다. 더 큰 쪽을 처리하는 반복도 동률 범위를 빼므로 매번 현재 범위가 줄어든다.

!!! warning "흔한 오해"
    `[less, greater)` 전체를 제외한다. 동률 구간 전체를 재귀 범위에 포함하면 전부 같은 입력에서 처리 범위가 줄지 않는다.

## 이론 3. 피벗, 동률, 시간 비용

길이가 `m`인 분할은 `Θ(m)`이다. 매번 두 바깥쪽 범위가 절반에 가까우면 깊이당 분할 비용 합이 `O(n)`이고 `Θ(log n)`단계를 거치는 균형 사례의 시간은 `Θ(n log n)`이다. 첫 값을 피벗으로 쓰는 예제에서는 서로 다른 키가 내림차순일 때 항상 최댓값을 먼저 고른다. 피벗을 뺀 왼쪽은 다시 내림차순이므로 `n, n-1, …, 2` 크기를 분할해 `Θ(n²)`가 된다. 모든 값이 같으면 첫 분할로 끝나고 `Θ(n)`이다.

양쪽을 모두 재귀 호출하는 구현은 불균형 입력에서 스택이 `Θ(n)`까지 깊어질 수 있다. 작은 쪽만 재귀 호출하면 활성 호출 깊이가 줄어든다. 무작위 피벗은 서로 다른 키에서 기대 시간을 `Θ(n log n)`으로 만들지만 개별 실행의 최악 경계는 여전히 이차 시간이다.

!!! warning "흔한 오해"
    스택을 `O(log n)`으로 줄여도 같은 피벗으로 같은 수의 분할을 수행하므로 시간의 최악 경계는 `Θ(n²)`다.

| 언어 | 표준 정렬과 분할 |
|---|---|
| Python | `sorted`와 `list.sort`는 안정 정렬이다. 예제의 교환 방식은 키가 같은 레코드 사이에서 입력 순서를 보장하지 않는다. |
| C17 | `qsort`의 이름만으로 내부에서 퀵 정렬을 쓴다고 가정할 수 없다. 비교 함수는 뺄셈의 오버플로를 피하려고 `(a > b) - (a < b)`처럼 작성할 수 있다. |
| C++20 | `std::sort`는 `O(n log n)` 비교를 보장한다. `std::partition`은 단항 조건을 기준으로 두 구간을 만들며 예제의 세 방향 분할과 계약이 다르다. |
| Rust | `sort_unstable`은 제자리에서 불안정 정렬을 수행하며 최악 `O(n log n)` 시간을 보장한다. |

## 예시 따라가기

저장소 루트에서 실행한다. 분할 결과의 동률 범위를 먼저 확인하고, 이어서 전체 정렬 결과를 확인한다.

```bash
python3 examples/algorithms/quick-sort-and-partitioning/demo.py
```

```python
--8<-- "examples/algorithms/quick-sort-and-partitioning/demo.py"
```

```text
--8<-- "examples/algorithms/quick-sort-and-partitioning/demo.expected"
```

## 직접 해 보기

1. `equal_range`에서 첫 원소로 분할한다. 빈 입력은 분할하지 않고 `(0, 0)`을 반환한다.
2. `sorted_copy`에서 입력을 보존하며 오름차순으로 정렬된 새 리스트를 반환한다.
3. `partition_is_valid`에서 비어 있지 않은 동률 범위와 각 구간의 값 조건을 검사한다. 구간 밖 보존과 순열은 원본을 복사해 따로 검사한다.

```python
--8<-- "examples/algorithms/quick-sort-and-partitioning/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. 피벗을 읽기 전에 빈 리스트를 처리한다. 나머지는 전체 반열린 범위로 `partition`을 호출한다.
    2. 먼저 리스트를 복사하고 `quick_sort`로 복사본을 바꾼 뒤 복사본을 반환한다. `quick_sort`의 반환값은 `None`이다.
    3. `0 <= lo <= less < greater <= hi <= len(values)`를 먼저 확인한다. 이후 세 구간의 모든 값에 각각 `<`, `==`, `>`를 적용한다. 자동 검사에서는 원본 복사본을 이용해 구간 밖과 순열도 따로 확인한다.

    ```python
    --8<-- "examples/algorithms/quick-sort-and-partitioning/practice_solution.py"
    ```

    ```text
    --8<-- "examples/algorithms/quick-sort-and-partitioning/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 05강 복습 · 안정 병합에서 동률을 만나면 어느 쪽을 고르는가?"
    ??? success "정답과 해설"
        **왼쪽**이다. 연속 구간을 반으로 나눴으므로 왼쪽의 동률 원소가 원래 앞에 있었다.

??? question "Q2. [3, 5, 3, 1, 2] 분할에서 5와 2를 바꾼 직후 scan은 어디에 있는가?"
    ??? success "정답과 해설"
        **인덱스 1**에 그대로 있다. 들어온 2를 다음 반복에서 분류해야 한다.

??? question "Q3. 이미 피벗과 같은 값이 모두 n개라면 몇 번 분할하는가?"
    `n ≥ 2`인 입력을 가정한다.

    ??? success "정답과 해설"
        **한 번**이다. 동률 범위가 전체를 덮고 두 바깥 범위가 비어 있다.

??? question "Q4. 분할이 끝나도 원래 범위와 같은 크기로 다시 정렬할 수 있는가?"
    ??? success "정답과 해설"
        **그럴 수 없다.** 입력에서 고른 피벗이 동률 범위에 적어도 하나 남아 두 후속 범위 모두 더 짧다.

??? question "Q5. 내림차순 고유 키에서 이 구현의 전체 시간과 스택 깊이는?"
    ??? success "정답과 해설"
        **시간 `Θ(n²)`, 활성 호출 깊이 `Θ(1)`**이다. 매번 작은 쪽이 비어 바로 반환하고 긴 쪽은 같은 호출에서 반복한다.

실행으로 확인할 수 있는 답과 추가 경계는 저장소 루트에서 `python3 examples/algorithms/quick-sort-and-partitioning/quiz_check.py`로 검사한다.

## 한 장 요약

- 피벗 값은 교환 전에 저장한다.
- 미처리 구간을 매 반복에서 한 칸 줄여 분할을 끝낸다.
- 동률 구간 전체를 빼고 두 바깥쪽만 정렬한다.
- 피벗은 총 분할 비용을, 작은 쪽 재귀는 활성 호출 깊이를 좌우한다.

[05강 병합 정렬과 분할 정복](merge-sort-and-divide-and-conquer.md) · [알고리즘 학습 경로](index.md) · [07강 힙 정렬과 상위 K개](heap-sort-and-top-k.md)

## 더 읽기

- [MIT OpenCourseWare · 퀵 정렬과 무작위화](https://ocw.mit.edu/courses/6-046j-introduction-to-algorithms-sma-5503-fall-2005/resources/lecture-4-quicksort-randomized-algorithms/)
- [Python 3.13 공식 정렬 가이드 · 안정성](https://docs.python.org/3.13/howto/sorting.html#sort-stability-and-complex-sorts)
- [WG14 N2310 · qsort, 7.22.5.2](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n2310.pdf)
- [C++20 작업 초안 N4861 · sort와 partition](https://timsong-cpp.github.io/cppwp/n4861/alg.sorting#sort)
- [Rust 표준 라이브러리 · sort_unstable](https://doc.rust-lang.org/std/primitive.slice.html#method.sort_unstable)
