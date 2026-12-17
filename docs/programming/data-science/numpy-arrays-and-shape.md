# 01. 배열 만들기와 모양

!!! abstract "이 강의의 핵심 한 줄"
    NumPy의 `ndarray`는 모든 원소가 같은 dtype인 N차원 배열이고, `shape`는 축마다의 길이를 담은 튜플이다. `reshape`는 원소 수를 지킨 채 모양만 바꾼다.

예상 소요 35분 · 선행 지식 Python 입문 01~08강(특히 05강 리스트) · 확인한 버전 Python 3.12, 3.13, 3.14, NumPy는 `requirements-data.txt`의 고정 버전

## 이번 강의의 목표

- `np.array`, `np.arange`, `np.linspace`, `np.zeros`, `np.ones`로 배열을 만들고 `shape`, `ndim`, `size`, `dtype`을 읽는다.
- 리스트와 `ndarray`가 어떻게 다른지 요소별 연산과 dtype으로 설명한다.
- `reshape`로 모양을 바꾸고 `-1`, `ValueError`, 뷰가 되는 경우를 설명한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
import numpy as np

a = np.array([1, 2, 3])
print(a * 2, [1, 2, 3] * 2)
```

무엇이 출력될까요? 이론 1에서 확인하세요.

## 이론 1. ndarray와 dtype

**NumPy**는 숫자 배열을 다루는 외부 라이브러리이고, 핵심 자료형이 **`ndarray`**입니다. `ndarray`는 원소가 모두 같은 **dtype**(데이터 종류. `int64`, `float64`, `bool` 등)인 N차원 격자입니다. dtype이 하나라서 섞어 만들면 모두를 담는 dtype으로 맞춰집니다. `np.array([1, 2.5, True])`는 `[1. 2.5 1.]`(`float64`)이고, 정수와 문자열을 섞으면 숫자가 `'1'`처럼 문자로 바뀐 문자열 dtype이 되어 `+ 1` 같은 숫자 연산은 `TypeError`입니다. 같은 dtype이라 값을 한 덩어리로 두고 반복문 없이 한꺼번에 연산하므로 큰 배열에서는 리스트 반복문보다 보통 훨씬 빠릅니다.

배열은 세 속성으로 설명합니다. **`shape`**는 축마다 길이를 담은 튜플, **`ndim`**은 축의 수, **`size`**는 전체 원소 수(`shape`의 곱)입니다. `[1, 2, 3]`의 `shape`는 `(3,)`(원소 하나인 튜플이라 쉼표가 붙습니다)이고, `[[1, 2, 3], [4, 5, 6]]`은 `(2, 3)`, 곧 2행 3열입니다. 중첩 리스트의 안쪽 길이가 다르면 `ValueError`입니다. 기본 정수 dtype은 보통 `int64`지만 플랫폼과 버전에 따라 `int32`일 수 있어서, 이 강의는 정수 여부(`dtype.kind`가 `'i'`)만 확인하거나 `dtype=`으로 직접 정합니다. 예측 문제의 답은 `[2 4 6] [1, 2, 3, 1, 2, 3]`입니다. 배열의 `*`는 요소별 곱, 리스트의 `*`는 반복입니다.

!!! warning "흔한 오해"
    리스트처럼 아무 타입이나 섞어 담는다고 생각하기 쉽습니다. 섞으면 dtype 하나로 맞춰져 값이 바뀝니다(`True`가 `1.0`). 또 `np.array(1, 2, 3)`처럼 값을 따로 주면 `TypeError`이니 `np.array([1, 2, 3])`로 씁니다.

## 이론 2. 배열을 만드는 함수

기존 데이터는 `np.array(리스트)`로 만듭니다. 모양만 정해 채울 때는 `np.zeros(shape)`와 `np.ones(shape)`를 쓰며 `shape`는 `(2, 3)`처럼 튜플로 줍니다(정수 하나면 1차원). 기본 dtype은 `float64`이고 정수가 필요하면 `dtype=np.int32`처럼 지정합니다. 수열은 두 함수로 만듭니다. `np.arange(시작, 끝, 간격)`은 `range`처럼 끝을 포함하지 않는 수열이지만(실수 간격은 아래 주의), `np.linspace(시작, 끝, 개수)`는 구간을 **개수**만큼 같은 간격으로 나누며 기본적으로 끝을 포함합니다(`np.linspace(0, 1, 5)`는 `[0. 0.25 0.5 0.75 1.]`).

`arange`는 간격이 실수일 때 조심합니다. 원소 수를 `ceil((끝 - 시작) / 간격)`으로 계산해서 나눗셈 오차가 있으면 의도와 다른 개수가 나옵니다. `np.arange(0, 2.1, 0.3)`은 `2.1 / 0.3`이 `7.000000000000001`이라 7개가 아닌 8개이고 끝점 2.1이 들어옵니다. 실수 구간은 개수를 직접 정하는 `linspace`가 안전합니다.

!!! warning "흔한 오해"
    `arange`가 `range`처럼 끝 직전에서 멈춘다고 생각하기 쉽습니다. 정수 인자는 맞지만 실수 간격은 위처럼 끝점이 들어올 수 있습니다. `np.zeros(2, 3)`도 오류입니다. 둘째 자리가 dtype이라 `TypeError`이고 `np.zeros((2, 3))`이 맞습니다.

## 이론 3. shape와 reshape

`a.reshape(새 모양)`은 원소 수가 같은 새 모양의 배열을 돌려줍니다. 원소 수가 맞지 않으면 `ValueError`이고, 한 축에 `-1`을 쓰면 나머지에서 길이를 계산합니다(`-1`은 한 번만). 원소는 행 우선, 곧 마지막 축이 가장 빨리 변하는 순서로 채웁니다(`np.arange(6).reshape(2, 3)`은 `[[0 1 2], [3 4 5]]`). `reshape`는 `a`를 바꾸지 않고 새 배열 객체를 돌려줍니다.

새 배열은 원소를 복사하지 않고 같은 메모리를 다른 모양으로 보는 **뷰**일 수 있습니다. 행 우선으로 빈틈없이 놓인 배열(`np.arange`, `np.zeros`, `np.array`로 방금 만든 배열)의 `reshape`는 뷰이고, 한쪽을 바꾸면 다른 쪽도 바뀝니다. 그렇지 않은 배열(예: 열 우선으로 놓인 전치 `a.T`)은 모양에 따라 뷰일 수도 복사일 수도 있습니다. 어느 쪽인지는 `np.shares_memory(a, b)`로 확인합니다. 이 함수는 두 배열의 실제 데이터 영역이 겹치는지 답하므로 비어 있지 않은 배열에서 확인하세요. 원소가 없는 빈 배열은 뷰여도 `False`입니다.

!!! warning "흔한 오해"
    `a.reshape(2, 3)`만 호출하면 `a`의 모양이 바뀐다고 생각하기 쉽습니다. 결과를 받아야 하며 `a.shape`는 그대로입니다. 반대로 받은 배열이 뷰이면 그 값을 바꿀 때 원본도 바뀝니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/numpy-run-intro.md"

```bash
python3 examples/data-science/numpy-arrays-and-shape/demo.py
```

```python
--8<-- "examples/data-science/numpy-arrays-and-shape/demo.py"
```

```text
--8<-- "examples/data-science/numpy-arrays-and-shape/demo.expected"
```

확인할 것: 같은 `[1, 2, 3]`인데 `*`의 결과가 다릅니다. `reshape`한 배열을 바꾸자 `six`도 바뀌었고 `np.shares_memory`가 `True`입니다.

## 직접 해 보기

**교실 좌석표**를 완성합니다. 뼈대의 `TODO` 세 곳을 채우세요.

```python
--8<-- "examples/data-science/numpy-arrays-and-shape/practice_starter.py"
```

1. `np.arange(1, 13)`의 `shape`와 `size`를 출력합니다.
2. `reshape(3, -1)`로 3줄 좌석표를 만들어 `shape`와 표를 출력합니다.
3. `np.zeros(seats.shape, dtype=np.int32)`의 `dtype`과 `shape`를 출력합니다.
4. 도전: `reshape(5, -1)`의 결과를 예측하고 예외 이름만 출력합니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/data-science/numpy-arrays-and-shape/practice_solution.py"
    ```

    출력입니다. 도전의 답은 마지막 줄 `ValueError`입니다. 12는 5로 나누어떨어지지 않습니다.

    ```text
    --8<-- "examples/data-science/numpy-arrays-and-shape/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. Python 05강 복습: `L = [1, 2, 3, 4]; M = L[1:3]; M[0] = 99` 뒤 `L`은?"
    A) `[1, 2, 3, 4]`  B) `[1, 99, 3, 4]`  C) `[99, 2, 3, 4]`  D) 오류

    ??? success "정답과 해설"
        **A**. 리스트의 슬라이스는 새 리스트라 `M`을 바꿔도 `L`은 그대로입니다. 배열의 슬라이스는 다음 강의에서 비교합니다.

??? question "Q2. `np.array([1, 2.5, True])`의 결과는?"
    A) `[1, 2.5, True]`  B) `[1. 2.5 1.]`  C) `[1 2 1]`  D) `TypeError`

    ??? success "정답과 해설"
        **B**. dtype은 하나라 모두를 담는 `float64`로 맞춰지고 `True`는 `1.0`이 됩니다.

??? question "Q3. `np.arange(10).reshape(3, 4)`가 오류인 이유는?"
    ??? success "정답과 해설"
        원소는 10개인데 `3 * 4 = 12`칸이라 맞지 않아 `ValueError`입니다.

??? question "Q4. `np.arange(0, 2.1, 0.3).size`는?"
    A) 7  B) 8  C) 2.1  D) 오류

    ??? success "정답과 해설"
        **B**. `2.1 / 0.3`이 `7.000000000000001`이라 올림하면 8이고 끝점 2.1이 들어옵니다. 개수는 `np.linspace`로 정합니다.

??? question "Q5. `a = np.arange(6); b = a.reshape(2, 3); b[0, 0] = 9` 뒤 `a[0]`은?"
    ??? success "정답과 해설"
        `9`. 행 우선으로 빈틈없이 놓인 `a`의 `reshape`는 뷰라 같은 메모리를 보기 때문입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `ndarray`는 원소가 모두 같은 dtype인 N차원 배열이고 섞어 만들면 dtype 하나로 맞춰진다.
    2. `shape`(축별 길이 튜플), `ndim`(축 수), `size`(원소 수)로 모양을 읽는다.
    3. `zeros`·`ones`·`arange`·`linspace`로 만든다. 실수 간격의 `arange`는 끝점이 들어올 수 있어 개수를 정하는 `linspace`가 안전하다.
    4. `reshape`는 원소 수가 같아야 하고 `-1`은 한 축만 쓴다. 원본은 두고 새 배열을 돌려준다.
    5. 행 우선으로 빈틈없이 놓인 배열의 `reshape`는 뷰라 값을 공유하고, 그렇지 않으면 복사일 수 있어 비어 있지 않은 배열은 `np.shares_memory`로 확인한다.

!!! failure "가장 흔한 실수 3가지"
    - `np.array(1, 2, 3)`이나 `np.zeros(2, 3)`처럼 리스트·튜플 없이 쓴다.
    - `a.reshape(2, 3)`의 결과를 받지 않고 `a`가 바뀌었다고 기대한다.
    - 실수 간격 `arange`의 개수와 끝점을 확인하지 않는다.

다음 강의: **02. 인덱싱, 슬라이싱, 불리언 마스크**

## 더 읽기

- [NumPy 공식 문서: 입문자를 위한 기본](https://numpy.org/doc/stable/user/absolute_beginners.html)
- [numpy.arange 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.arange.html)
- [numpy.reshape 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.reshape.html)
