# 04. 정렬·집합·누적과 축 연산

!!! abstract "이 강의의 핵심 한 줄"
    `np.sort`는 정렬된 복사본을, `a.sort()`는 제자리 정렬 뒤 `None`을 돌려준다. `argsort`·`argmax`는 값이 아닌 위치를, `unique`는 중복을 없앤 (기본값에서 정렬된) 결과를, `cumsum`은 누적합을 구한다. `axis`를 생략했을 때의 방향이 함수마다 달라서 `axis`를 직접 쓴다.

예상 소요 35분 · 선행 지식 NumPy 01~03강 · 확인한 버전 Python 3.12, 3.13, 3.14, NumPy는 `requirements-data.txt`의 고정 버전

## 이번 강의의 목표

- `np.sort`와 `a.sort()`의 차이를 설명하고 `argsort`로 다른 배열을 같은 순서로 정렬한다.
- `unique`로 중복 없는 값과 개수를, `cumsum`·`argmax`·`argmin`으로 누적합과 위치를 구한다.
- `np.where(조건, x, y)`로 값을 고르고, `axis`를 생략했을 때의 동작을 예측한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
import numpy as np

a = np.array([3, 1, 2])
b = a.sort()
print(a, b)
```

무엇이 출력될까요? 이론 1에서 확인하세요.

## 이론 1. 정렬과 중복 없애기

`np.sort(a)`는 오름차순으로 정렬한 새 배열을 돌려주고 `a`는 그대로입니다. `a.sort()`는 `a` 자신을 제자리에서 정렬하고 `None`을 돌려줍니다. 그래서 예측 문제의 답은 `[1 2 3] None`입니다(`a = a.sort()`는 `a`를 `None`으로 만듭니다). 1차원의 내림차순은 `np.sort(a)[::-1]`이고 `nan`이 있으면 맨 앞에 옵니다. 둘 다 2차원 이상에서 `axis`를 생략하면 마지막 축을 따라, 곧 2차원이면 각 행 안에서 정렬합니다. 평탄화해 정렬하는 `axis=None`은 함수 `np.sort`만 받고 메서드 `a.sort(axis=None)`은 `TypeError`입니다.

`np.argsort(a)`는 값 대신 정렬된 순서의 **위치**를 돌려줍니다. 1차원 `a`에서 `a[np.argsort(a)]`는 `np.sort(a)`와 같고, 같은 위치를 다른 배열에 쓰면 짝을 맞춰 정렬됩니다(`days[np.argsort(sales)]`). 같은 값이 여럿일 때 그 원래 순서는 기본값(`quicksort`)이 보장하지 않으며 `kind="stable"` 또는 `stable=True`로 보장할 수 있습니다. 이 결과를 `[::-1]`로 뒤집으면 같은 값의 순서도 뒤집힙니다.

`np.unique(a)`는 중복을 없앤 값을 (기본값 `sorted=True`에서) 정렬해 돌려주고, `axis`를 주지 않으면 다차원 입력을 평탄화해 처리합니다. `return_counts=True`이면 `(값, 개수)` 두 배열을 돌려주며 같은 위치끼리 짝이고 `axis`를 주지 않았을 때 개수의 합은 `a.size`입니다.

!!! warning "흔한 오해"
    정렬 결과를 `b = a.sort()`로 받으면 `None`입니다. 또 `argsort`의 기본 결과에서 같은 값의 순서가 지켜진다고 믿기 쉽지만 기본값은 보장하지 않으며 `kind="stable"` 또는 `stable=True`로 보장할 수 있습니다. `nan`이 있으면 `sort`는 `nan`을 맨 뒤에 둡니다.

## 이론 2. 누적합과 위치 찾기

`np.cumsum(a)`의 `i`번째 값은 `a[0]`부터 `a[i]`까지의 합입니다. `axis`를 생략하면 평탄화한 1차원(길이 `a.size`)이고, `axis=k`이면 모양이 그대로이며 `k`번 축 방향으로 쌓입니다. `int8`처럼 기본 정수보다 좁은 부호 있는 정수와 `bool`은 기본 정수로 올려 누적하므로 `int8`의 `[100, 100]`은 `[100 200]`이고, `dtype=np.int8`을 지정하면 `[100 -56]`으로 한 바퀴 돕니다(`bool`은 참의 개수가 쌓입니다).

`np.argmax(a)`와 `np.argmin(a)`는 최댓값·최솟값의 위치를 돌려주고, 같은 값이 여럿이면 **첫 번째** 위치입니다. `axis`를 생략하면 평탄화한 배열에서의 위치이고(`np.unravel_index`로 행·열로 바꿉니다), `axis=k`이면 `k`번 축이 사라진 결과입니다. 값 자체는 `a.max()`입니다. `nan`이 섞이면 둘 다 첫 `nan`의 위치를 돌려줍니다.

!!! warning "흔한 오해"
    2차원에서 `argmax`가 (행, 열)을 준다고 생각하기 쉽지만 `axis`가 없으면 정수 하나입니다. 또 비어 있지 않은 `x`에서 `np.argmax(x >= 목표)`는 첫 참의 위치를 주지만, 참이 하나도 없으면 `0`이라 `(x >= 목표).any()`로 먼저 확인해야 합니다.

## 이론 3. where와 axis

`np.where(조건, x, y)`는 조건·`x`·`y`를 브로드캐스팅해 참인 자리는 `x`, 거짓인 자리는 `y`로 채운 새 배열을 만들고 dtype은 둘을 담는 것입니다. `x`와 `y`는 고르기 전에 전체가 계산됩니다. 인자가 조건 하나뿐인 `np.where(조건)`은 고르는 함수가 아니라 `np.nonzero(조건)`과 같아서, 참인 자리의 위치를 축마다 하나씩 담은 튜플입니다.

`axis`를 생략했을 때의 방향은 이렇습니다. 헷갈리지 않게 늘 `axis`를 적습니다.

| 함수 | `axis` 생략 | `axis=k` |
|---|---|---|
| `sort`, `argsort` | 마지막 축 | `k`번 축 방향, 모양 유지 |
| `cumsum` | 평탄화 | `k`번 축 방향, 모양 유지 |
| `argmax`, `argmin` | 평탄화 | `k`번 축이 사라짐 |

!!! warning "흔한 오해"
    `np.where(z != 0, 1 / z, 0)`가 참인 쪽만 계산한다고 생각하기 쉽지만 `1 / z`는 모든 원소에 대해 계산되어 `z`에 `0`이 있으면 경고가 납니다. 또 `sort`·`cumsum`·`argmax`가 `axis`를 생략하면 모두 같은 방향이라고 믿기 쉽지만 위 표처럼 다릅니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/numpy-run-intro.md"

```bash
python3 examples/data-science/numpy-sorting-and-cumulative/demo.py
```

```python
--8<-- "examples/data-science/numpy-sorting-and-cumulative/demo.py"
```

```text
--8<-- "examples/data-science/numpy-sorting-and-cumulative/demo.expected"
```

확인할 것: `sales`는 `np.sort` 뒤에도 그대로이고 `sort()`는 `None`을 돌려주며, 최댓값 20이 두 번이라 `argmax`는 첫 번째인 2입니다. `grid`에서는 `axis`를 생략한 결과와 `axis=0`·`axis=1`의 결과가 다릅니다.

## 직접 해 보기

**판매 기록 정리**를 완성합니다. 뼈대의 `TODO` 세 곳을 채우세요.

```python
--8<-- "examples/data-science/numpy-sorting-and-cumulative/practice_starter.py"
```

1. 판매량이 많은 상위 3일의 이름을 출력합니다.
2. 누적 판매량이 목표 이상이 되는 첫 요일의 이름을 출력합니다.
3. 가게마다 가장 많이 판 날의 열 위치와, 가게 방향으로 누적한 표를 출력합니다.
4. 도전: 목표가 100이면 `np.argmax`가 `0`을 돌려주는 문제를 막는 코드를 씁니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/data-science/numpy-sorting-and-cumulative/practice_solution.py"
    ```

    출력입니다. 상위 3개 값 20, 18, 15에는 동점이 없어 정렬 방식과 상관없이 같습니다.

    ```text
    --8<-- "examples/data-science/numpy-sorting-and-cumulative/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 3강 복습: `shape`가 `(2, 3)`인 `a`에서 `a.sum(axis=1)`의 `shape`는?"
    ??? success "정답과 해설"
        `(2,)`. `axis=1`은 1번 축을 합쳐 없애므로 행마다 하나가 남습니다.

??? question "Q2. `a = np.array([3, 1, 2]); b = a.sort()` 뒤 `a`와 `b`는?"
    A) `[1 2 3]`, `[1 2 3]`  B) `[3 1 2]`, `[1 2 3]`  C) `[1 2 3]`, `None`  D) `None`, `[1 2 3]`

    ??? success "정답과 해설"
        **C**. `a.sort()`는 `a`를 제자리에서 정렬하고 `None`을 돌려줍니다. 복사본이 필요하면 `np.sort(a)`입니다.

??? question "Q3. `np.argmax(np.array([[1, 9], [9, 2]]))`는?"
    A) `1`  B) `2`  C) `(0, 1)`  D) `9`

    ??? success "정답과 해설"
        **A**. `axis`가 없으면 평탄화한 `[1, 9, 9, 2]`에서 찾고 최댓값 9가 둘이라 첫 번째 위치 1입니다.

??? question "Q4. `np.unique(np.array([[2, 1], [2, 3]]), return_counts=True)`의 결과는?"
    ??? success "정답과 해설"
        값 `[1 2 3]`과 개수 `[1 2 1]`. `axis` 없이는 2차원 입력이 평탄화되고 값은 정렬되며 개수는 같은 위치의 값과 짝입니다.

??? question "Q5. `np.argsort`로 같은 값 원소들의 원래 순서가 유지되도록 보장하려면?"
    ??? success "정답과 해설"
        `kind="stable"` 또는 `stable=True`를 지정하면 됩니다. 기본값은 같은 값의 순서를 보장하지 않습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `np.sort(a)`는 복사본, `a.sort()`는 제자리이며 `None`을 돌려준다.
    2. `argsort`는 정렬 순서의 위치를 주고, 같은 값의 원래 순서는 기본값에서 보장되지 않으며 `kind="stable"` 또는 `stable=True`로 보장할 수 있다.
    3. `unique`는 기본값(`sorted=True`)에서 정렬된 중복 없는 값을 주고 `axis` 없이는 평탄화하며, `return_counts=True`로 개수를 얻는다.
    4. `argmax`·`argmin`은 같은 값이면 첫 위치를 주고, `axis`가 없으면 평탄화한 위치다.
    5. `np.where(조건, x, y)`는 고르고, `np.where(조건)`은 `nonzero`와 같다. `axis`의 기본 방향은 함수마다 달라 직접 쓴다.

!!! failure "가장 흔한 실수 3가지"
    - `a = a.sort()`로 `a`를 `None`으로 만든다.
    - 비어 있지 않은 배열에서 참이 하나도 없는데 `np.argmax(조건)`의 `0`을 첫 참의 위치로 믿는다.
    - `where`가 고르지 않은 쪽 식을 계산하지 않는다고 믿고 경고를 놓친다.

다음 강의: **05. 난수와 선형대수 입문**

## 더 읽기

- [numpy.sort 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.sort.html)
- [numpy.argsort 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html)
- [numpy.unique 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.unique.html)
- [numpy.where 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.where.html)
