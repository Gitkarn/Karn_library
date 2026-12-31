# 02. 선형 탐색과 이진 탐색

예상 소요 50분 · 선행 지식 [01강 명세와 불변식](specifications-invariants-and-boundary-tests.md), [자료구조 02강 배열](../data-structures/arrays-and-amortized-analysis.md) · 확인한 버전 Python 3.13

!!! abstract "이 강의의 핵심 한 줄"
    이진 탐색은 정렬된 입력에서 조건이 바뀌는 첫 경계를 좁히고, 경계의 원소를 다시 확인해 일치 여부를 결정한다.

## 이번 강의의 목표

- 정렬 여부에 맞춰 선형 탐색과 이진 탐색을 고른다.
- 반열린 탐색 구간의 이동을 그리고 중복 키의 첫 위치를 구한다.
- 삽입 위치와 일치 여부를 구분하고 길이와 같은 경계를 검사한다.

## 먼저 예측해 보기

정렬된 배열에서 3의 첫 위치와 4를 끼울 위치를 각각 예상한다. 8을 끼울 위치에는 실제 원소가 있는가?

~~~text
인덱스    0  1  2  3  4  | 5
값        1  3  3  3  7  | 끝 경계
찾는 값   3, 4, 8
~~~

## 이론 1. 순서 제약 없는 선형 탐색

`linear_first`는 정수 배열을 앞에서 읽어 처음 같은 원소의 인덱스를 돌려준다. 일치가 없으면 `None`이다. 중복이 있는 `[7, 3, 1, 3]`에서 3을 찾으면 1에서 멈춘다. 인덱스 0은 유효한 결과다.

~~~text
값:       7     3     1     3
검사:    다름  같음   ·     ·
위치:     0     1     2     3
~~~

인덱스 `i`의 검사 직전에는 `[0, i)`에 찾는 값이 없다. 빈 접두 구간에서 시작해 현재 비교가 실패할 때만 다음 자리로 넘어가므로 이 조건이 유지된다. 일치 시 그 위치가 첫 번째이며, 끝에 도달하면 전체 입력에 일치가 없다. 비교는 첫 자리에서 성공하면 한 번, 없거나 마지막 자리에서 처음 발견하면 `n`번이다. 최선 시간은 `Θ(1)`, 최악은 `Θ(n)`, 보조 공간은 `Θ(1)`이다.

!!! warning "흔한 오해"
    먼저 정렬한 뒤 찾으면 원래 위치와 정렬 뒤 위치가 달라질 수 있다. 원래 첫 위치가 필요하면 호출 전에 계약을 확인한다.

## 이론 2. 정렬 전제와 반열린 구간

`lower_bound(values, target)`는 비내림차순 정수 배열에서 목표 이상인 첫 원소의 인덱스를 반환한다. 없으면 길이 `n`을 반환한다. 정렬되어 있으므로 `value < target`이 참인 접두 구간 뒤에는 거짓인 접미 구간만 온다. 중간에 거짓에서 참으로 돌아가는 정렬되지 않은 입력은 예제의 전제 밖이다. 함수는 정렬 여부를 따로 검사하지 않는다.

~~~text
target = 3, values = [1, 3, 3, 3, 7]
[lo, hi)   mid  값    다음 [lo, hi)
[0, 5)      2   3      [0, 2)
[0, 2)      1   3      [0, 1)
[0, 1)      0   1      [1, 1) → 경계 1
~~~

`[0, lo)`의 값은 모두 목표보다 작고, `[hi, n)`의 값은 모두 목표 이상이라는 불변식을 둔다. 처음에는 두 부분이 비어 있다. 중간값이 작으면 정렬 전제에 의해 `mid`까지 모두 작으므로 `lo = mid + 1`로 옮긴다. 그 외에는 `mid`부터 오른쪽이 모두 목표 이상이므로 `hi = mid`가 된다. 매번 길이 `hi - lo`가 줄고, 0이 되면 합쳐진 두 경계가 삽입 위치다. `[lo, hi)`는 아직 비교할 인덱스 범위이며, 찾는 삽입 위치는 양 끝을 포함한 `[lo, hi]` 어디든 될 수 있다.

!!! warning "흔한 오해"
    중간값이 목표와 같더라도 즉시 반환하면 첫 위치를 건너뛸 수 있다. 위 예에서는 처음 만난 3의 위치 2에서 왼쪽 경계를 계속 찾는다.

## 이론 3. 일치 판정, 비용과 표준 연산

4의 삽입 위치는 4지만 그 자리의 값은 7이므로 일치는 없다. 8의 삽입 위치는 5로 배열 밖이다. `binary_first`는 경계가 길이보다 작은지 먼저 검사하고 그때만 원소를 읽는다. 빈 배열에서는 경계가 0이며 일치할 원소는 없다.

한 번 비교할 때 남은 길이는 최대 이전 길이의 절반으로 줄어든다. 임의 접근과 정수 비교를 상수 비용으로 두면 `n > 0`에서 최악 시간은 `Θ(log(n + 1))`, 보조 공간은 `Θ(1)`이다. 배열을 준비하는 정렬 비용은 이 분석에 포함되지 않는다. 연결 리스트처럼 중간 위치로 이동하는 비용이 큰 구조에서는 비교 횟수만으로 전체 시간을 판단할 수 없다.

| 언어 | 경계를 구하는 방법 |
|---|---|
| Python | `bisect.bisect_left`가 같은 삽입 위치를 반환한다. 일치 판정은 호출자가 한다. |
| C17 | `bsearch`는 일치 원소의 포인터 또는 널 포인터를 반환한다. 중복의 첫 위치 계약에는 직접 경계 탐색을 쓴다. `size_t` 경계가 유효하면 `lo + (hi - lo) / 2`로 중간을 구할 수 있다. |
| C++20 | `std::lower_bound`는 첫 경계의 반복자를 반환한다. 반환값이 끝 반복자라면 역참조할 수 없다. 임의 접근 반복자에서는 이동도 효율적이다. |
| Rust | 슬라이스의 `partition_point`에 각 값이 `target`보다 작은지 검사하는 클로저를 넘기면 경계를 얻는다. `binary_search`는 중복 중 아무 일치 위치를 반환할 수 있다. |

!!! warning "흔한 오해"
    `lo = mid`는 길이 1인 구간에서 같은 상태를 반복할 수 있다. 작은 값으로 확인한 `mid`까지 빼려면 `lo = mid + 1`이 필요하다.

## 예시 따라가기

저장소 루트에서 아래 예제를 실행한다. 출력은 목표, 삽입 위치, 첫 일치 위치 순서다. `None`은 일치를 찾지 못했음을 나타내며 인덱스 0과 구분한다.

```bash
python3 examples/algorithms/linear-and-binary-search/demo.py
```

```python
--8<-- "examples/algorithms/linear-and-binary-search/demo.py"
```

```text
--8<-- "examples/algorithms/linear-and-binary-search/demo.expected"
```

## 직접 해 보기

1. `upper_bound`는 비내림차순 배열에서 `target`보다 큰 첫 위치를 반환한다. 모두 작거나 같으면 길이를 반환한다.
2. `equal_range`는 목표와 같은 값들이 차지하는 인덱스 구간 `[left, right)`의 경계를 튜플로 반환한다. 일치가 없다면 두 경계가 같다.
3. `range_count`는 값이 `[low, high)`에 있는 원소 수를 구한다. `low > high`이면 `ValueError`이고 두 값이 같으면 결과는 0이다.

```python
--8<-- "examples/algorithms/linear-and-binary-search/practice_starter.py"
```

??? example "실습 해설과 정답 코드"

    1. `values[mid] <= target`이면 왼쪽 부분도 전부 목표 이하이므로 `lo`를 `mid + 1`로 옮긴다.
    2. 왼쪽 경계는 목표 이상인 첫 위치, 오른쪽 경계는 목표 초과인 첫 위치다. 두 위치의 차이가 일치 원소의 수다.
    3. 두 값에 모두 `lower_bound`를 적용해 높은 경계에서 낮은 경계를 뺀다. 끝값과 같은 원소는 세지 않는다.

    ```python
    --8<-- "examples/algorithms/linear-and-binary-search/practice_solution.py"
    ```

    ```text
    --8<-- "examples/algorithms/linear-and-binary-search/practice_solution.expected"
    ```

## 확인 퀴즈

??? question "Q1. 01강 복습 · 첫 일치를 검사하기 전의 불변식은?"
    선형 탐색에서 다음 인덱스를 `i`라 둔다.

    ??? success "정답과 해설"
        **`[0, i)`에 목표가 없다.** 현재 자리에서 일치할 때 첫 위치라는 뜻이다.

??? question "Q2. [1, 3, 3, 3, 7]에서 3의 lower_bound는?"
    A) 0  B) 1  C) 2  D) 4

    ??? success "정답과 해설"
        **B**. 첫 3의 위치인 1이다.

??? question "Q3. 같은 배열에서 4의 삽입 위치와 첫 일치 결과는?"
    삽입 위치의 실제 값을 읽어 본다.

    ??? success "정답과 해설"
        **4와 `None`**이다. 인덱스 4의 값 7은 4와 다르다.

??? question "Q4. 빈 배열에서 lower_bound와 binary_first의 결과는?"
    배열 길이와 끝 인덱스에 주목한다.

    ??? success "정답과 해설"
        **0과 `None`**이다. 끝 경계 0은 반환할 수 있고 원소를 읽을 수는 없다.

??? question "Q5. 길이 1인 구간에서 중간값이 목표보다 작으면 lo가 어떻게 변하는가?"
    `mid`와 `lo`가 같은 경우다.

    ??? success "정답과 해설"
        **`mid + 1`로 이동**한다. 확인한 유일한 원소를 빼고 구간을 비운다.

실행으로 확인할 수 있는 답과 추가 경계는 저장소 루트에서 `python3 examples/algorithms/linear-and-binary-search/quiz_check.py`로 검사한다.

## 한 장 요약

- 선형 탐색은 정렬을 요구하지 않으며 먼저 일치한 원래 위치를 찾는다.
- 이진 탐색 전에 검색 조건이 바뀌는 경계를 정한다.
- 삽입 위치는 길이와 같을 수 있으므로 일치 검사 전에 범위를 확인한다.
- 중복의 첫 위치, 빈 배열, 목표가 양 끝을 벗어나는 경우를 검사한다.

[01강 명세·불변식·경계 테스트](specifications-invariants-and-boundary-tests.md) · [알고리즘 학습 경로](index.md) · [03강 재귀·종료 조건·호출 스택](recursion-and-call-stack.md)

## 더 읽기

- [Python 표준 라이브러리 · bisect의 삽입 위치](https://docs.python.org/3/library/bisect.html)
- [WG14 N2310 · bsearch, 7.22.5.1](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n2310.pdf)
- [C++20 작업 초안 N4861 · binary search](https://timsong-cpp.github.io/cppwp/n4861/alg.sorting#alg.binary.search)
- [Rust 표준 라이브러리 · partition_point](https://doc.rust-lang.org/std/primitive.slice.html#method.partition_point)
