# 05. 난수와 선형대수 입문

!!! abstract "이 강의의 핵심 한 줄"
    `np.random.default_rng(시드)`의 같은 값은 같은 시드·호출 순서·NumPy 빌드와 환경에서만 기대할 수 있어서, 난수는 값이 아니라 모양·범위·이론값 근처로 확인한다. 행렬 곱은 `(m, n) @ (n, k)`이면 `(m, k)`이고, `np.linalg.solve`는 정방·비특이 행렬의 연립방정식을 푼다.

예상 소요 40분 · 선행 지식 NumPy 01~04강 · 확인한 버전 Python 3.12, 3.13, 3.14, NumPy는 `requirements-data.txt`의 고정 버전

## 이번 강의의 목표

- `default_rng(시드)`로 난수를 만들고 재현성이 보장되는 범위를 설명한다.
- 난수 값을 찍지 않고 모양·범위·이론값 근처를 허용 오차로 확인하는 시뮬레이션을 쓴다.
- `@`의 모양 규칙으로 결과 `shape`를 예측하고 `solve`로 연립방정식을 푼다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
import numpy as np

A = np.array([[1, 2], [3, 4]])
print(A * A)
print(A @ A)
```

무엇이 출력될까요? 이론 3에서 확인하세요.

## 이론 1. 난수 생성기와 재현성

`rng = np.random.default_rng(시드)`로 난수 생성기를 만듭니다. `rng.random(size)`는 0 이상 1 미만의 실수, `rng.integers(low, high, size)`는 `low` 이상 `high` **미만**(기본값 `endpoint=False`)의 정수를 만들고 `size`에 `(2, 3)` 같은 모양을 줄 수 있습니다. 같은 `rng`로 이어서 뽑으면 수열의 다음 값이 나오고, 같은 시드로 `default_rng`를 새로 만들면 처음부터 같은 수열입니다.

NumPy 문서가 보장하는 재현성은 같은 시드, 같은 호출 순서와 인자, 같은 NumPy 빌드와 환경에서 같은 값이라는 범위입니다. 버전이나 컴퓨터가 다르면 보장이 없어서 이 과정은 난수 값을 출력하지 않고 모양·범위·평균 같은 성질만 단언합니다. `np.random.seed`와 `np.random.rand` 같은 옛 함수는 프로그램 전체가 공유하는 전역 상태 하나를 쓰므로 쓰지 않습니다.

!!! warning "흔한 오해"
    시드를 고정하면 어디서나 같은 값이 나온다고 믿기 쉽지만 보장 범위는 위와 같습니다. 또 한 `rng`에서는 뽑을 때마다 수열의 다음 값이 나오고, 처음부터 같아지는 것은 같은 시드로 새로 만들 때입니다.

## 이론 2. 몬테카를로 시뮬레이션 맛보기

난수를 많이 뽑아 비율이나 평균으로 값을 어림하는 방법을 **몬테카를로**라 합니다. 주사위(`rng.integers(1, 7, size=60_000)`)의 평균은 이론값 3.5 근처입니다. π는 이렇게 어림합니다. `[0, 1)²`에 점을 균등하게 무작위로 찍으면 사분원(`x² + y² < 1`) 안에 들 확률이 π/4이므로 `4 * (안에 든 비율)`이 추정값이고, 불리언 배열의 `mean`이 참의 비율입니다.

표본 수 `n`이 클수록 보통 오차가 줄지만(표준오차는 `1/√n`에 비례) 결과가 이론값과 같다는 보장은 없습니다. 그래서 `== np.pi`가 아니라 `abs(추정 - np.pi) < 0.05`처럼 허용 오차로 확인하고, 허용 오차는 표준오차(`n = 100_000`에서 약 0.005)보다 훨씬 넉넉하게 잡습니다.

!!! warning "흔한 오해"
    `n`을 늘리면 이론값과 같아진다고 믿기 쉽지만 근처로 모일 뿐입니다. 허용 오차를 표준오차 가까이로 빡빡하게 잡으면 시드나 버전이 바뀔 때 단언이 깨집니다.

## 이론 3. 행렬 곱과 연립방정식

`A @ B`(`np.matmul`)는 행렬 곱이고, `A`가 `(m, n)`, `B`가 `(n, k)`이면 결과는 `(m, k)`입니다. `[i, j]` 원소는 `A`의 `i`행과 `B`의 `j`열의 대응 원소를 곱해 더한 값이고, 안쪽 길이 `n`이 다르면 `ValueError`입니다. 예측 문제의 답은 요소별 곱 `A * A`가 `[[1 4] [9 16]]`, 행렬 곱 `A @ A`가 `[[7 10] [15 22]]`입니다. 1차원도 쓸 수 있어 `(m, n) @ (n,)`은 `(m,)`, `(n,) @ (n, k)`는 `(k,)`, `(n,) @ (n,)`은 값 하나(내적)입니다. 순서를 바꾸면 결과가 다르거나 모양이 안 맞을 수 있습니다. `np.dot`은 1·2차원 배열끼리에서는 `@`와 같고, 3차원 이상이 끼면 달라질 수 있습니다. 전치 `A.T`는 2차원에서 행과 열을 맞바꾸고 1차원에서는 모양이 그대로입니다.

`np.linalg.solve(A, b)`는 `A x = b`의 `x`를 구합니다. `A`는 `(n, n)` 정방행렬이고 역행렬이 있어야(비특이) 해가 하나로 정해지며, `b`가 `(n,)`이면 `x`도 `(n,)`입니다. 정수를 넣어도 결과는 실수이고, 풀이는 `==`가 아니라 `np.allclose(A @ x, b)`로 확인합니다. `[[1, 2], [2, 4]]` 같은 특이행렬은 계산 중 특이로 감지되면 `LinAlgError`이고, 정방이 아니어도 `LinAlgError`입니다. 거의 특이한 행렬은 오류 없이 오차가 큰 해가 나올 수도 있습니다.

!!! warning "흔한 오해"
    `*`가 행렬 곱이라고 생각하기 쉽지만 요소별 곱입니다. 1차원 `v`의 `v.T`로 열벡터를 만든다고 믿기 쉽지만 `v.T`는 `v`와 같은 모양입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/numpy-run-intro.md"

```bash
python3 examples/data-science/numpy-random-and-linear-algebra/demo.py
```

```python
--8<-- "examples/data-science/numpy-random-and-linear-algebra/demo.py"
```

```text
--8<-- "examples/data-science/numpy-random-and-linear-algebra/demo.expected"
```

확인할 것: 난수 값은 찍지 않고 모양·범위·같은 시드의 일치·허용 오차만 찍으며, `(2, 3) @ (2, 2)`는 `ValueError`이고 정수를 넣은 `solve`의 결과는 `float64`입니다.

## 직접 해 보기

**시뮬레이션과 행렬**을 완성합니다. 뼈대의 `TODO` 세 곳을 채우세요.

```python
--8<-- "examples/data-science/numpy-random-and-linear-algebra/practice_starter.py"
```

1. 주사위 두 개의 합이 7인 비율이 이론값 1/6 근처인지 출력합니다.
2. 손님별 총액 `qty @ price`와 그 `shape`를 출력합니다.
3. `solve`로 연립방정식을 풀고 `allclose`로 확인합니다.
4. 도전: `price @ qty`가 오류인 이유를 `shape`로 설명하고 `price @ qty.T`를 출력합니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/data-science/numpy-random-and-linear-algebra/practice_solution.py"
    ```

    출력입니다. `(3,) @ (2, 3)`은 안쪽이 3과 2라 오류이고 전치한 `(3, 2)`와는 맞습니다.

    ```text
    --8<-- "examples/data-science/numpy-random-and-linear-algebra/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 4강 복습: 길이 600인 1차원 배열 `rolls`에서 `np.unique(rolls, return_counts=True)`의 개수 배열 합은?"
    ??? success "정답과 해설"
        `600`. 모든 원소가 어느 값엔가 한 번씩 세어지므로 합은 원소 수입니다.

??? question "Q2. `np.random.default_rng(5)`를 두 번 만들어 각각 `random(3)`을 뽑으면?"
    A) 매번 다르다  B) 같은 NumPy 빌드와 환경에서는 같은 값이다  C) 버전과 상관없이 늘 같다  D) 시드는 효과가 없다

    ??? success "정답과 해설"
        **B**. 같은 시드를 새 생성기에 주면 같은 수열이지만 보장은 같은 빌드와 환경까지이고 버전이 바뀌면 달라질 수 있습니다.

??? question "Q3. `p.shape`가 `(3, 2)`, `q.shape`가 `(2, 4)`일 때 `p @ q`의 `shape`와 `p @ p`의 결과는?"
    ??? success "정답과 해설"
        `(3, 4)`이고 `p @ p`는 `ValueError`입니다. `(3, 2) @ (3, 2)`는 안쪽이 2와 3으로 달라서입니다.

??? question "Q4. `np.linalg.solve(np.array([[1, 2], [2, 4]]), np.array([1, 2]))`가 내는 예외는?"
    ??? success "정답과 해설"
        `LinAlgError`. 둘째 행이 첫 행의 2배라 역행렬이 없는 특이행렬이고 `solve`가 이를 감지하기 때문입니다.

??? question "Q5. 몬테카를로로 얻은 π 추정값을 `== np.pi`로 단언하면 안 되는 이유는?"
    ??? success "정답과 해설"
        표본에서 나온 근삿값이라 이론값과 같다는 보장이 없기 때문입니다. `abs(추정 - np.pi) < 0.05`처럼 허용 오차로 확인합니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `default_rng(시드)`의 같은 값은 같은 시드·호출 순서·NumPy 빌드와 환경에서만 기대하고, 버전 사이의 동일성은 보장되지 않는다.
    2. 난수는 값이 아니라 모양·범위·이론값 근처(허용 오차)로 확인한다.
    3. `(m, n) @ (n, k)`는 `(m, k)`이고 안쪽이 다르면 `ValueError`이며, `*`는 요소별 곱이다.
    4. `v.T`는 1차원에서 그대로이고 2차원에서는 행과 열을 맞바꾼다.
    5. `solve(A, b)`는 정방·비특이 `A`에서 실수 해를 주고, 특이로 감지되면 `LinAlgError`이며 결과는 `allclose`로 확인한다.

!!! failure "가장 흔한 실수 3가지"
    - 시드를 고정했다고 버전이 달라도 같은 값이 나온다고 믿고 값을 단언한다.
    - 추정값이나 실수 결과를 `==`로 비교한다.
    - `*`를 행렬 곱으로 쓰거나 `(3,)`을 `.T`로 열벡터로 만들 수 있다고 믿는다.

다음 강의: **06. pandas 첫걸음: Series와 DataFrame**

## 더 읽기

- [NumPy 공식 문서: 난수 호환성 정책](https://numpy.org/doc/stable/reference/random/compatibility.html)
- [numpy.random.Generator 레퍼런스](https://numpy.org/doc/stable/reference/random/generator.html)
- [numpy.linalg.solve 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.linalg.solve.html)
