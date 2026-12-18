# 08. 기술통계: 중심과 퍼짐

!!! abstract "이 강의의 핵심 한 줄"
    기술통계는 데이터를 **중심**(평균·중앙값·최빈값)과 **퍼짐**(분산·표준편차·사분위수)으로 요약한다. 분산은 `ddof`, 사분위수는 보간 방법에 따라 값이 달라지므로 설정을 함께 말한다.

예상 소요 40분 · 선행 지식 NumPy 01~05강 · 확인한 버전 Python 3.12, 3.13, 3.14, NumPy는 `requirements-data.txt`의 고정 버전

## 이번 강의의 목표

- 평균·중앙값·최빈값을 구분하고 NumPy로 구한다.
- `ddof`와 사분위수 `method`에 따라 값이 달라지는 경우를 설명한다.
- 이상치 한 개의 영향을 확인하고 z-점수로 표준화한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
import numpy as np

x = np.array([1, 2, 3, 100])
print(x.mean(), np.median(x))
```

무엇이 출력될까요? 이론 1에서 확인하세요.

## 이론 1. 중심: 평균·중앙값·최빈값

**평균**은 합을 개수로 나눈 값입니다. 정수 배열이어도 `mean`은 실수이지만 합을 `//`로 나누면 소수 부분이 사라진 내림 정수입니다. 빈 배열의 `mean`은 `nan`과 `RuntimeWarning`입니다. **중앙값**은 정렬한 가운데 값이고, 개수가 짝수이면 가운데 두 값의 평균이라 데이터에 없는 값일 수 있습니다(예측 문제의 답은 `26.5 2.5`). **최빈값**은 가장 자주 나온 값으로, 같은 횟수의 값이 여럿일 수 있고 모두 한 번씩이면 전부 동률(없다고 보는 정의도 있음)이며 빈 데이터에는 없습니다. NumPy에 함수가 없어 `np.unique(..., return_counts=True)`로 찾습니다.

!!! warning "흔한 오해"
    "평균이 중앙값보다 크면 오른쪽으로 치우쳤다"는 큰 이상치가 있을 때 흔하지만 보장은 아닙니다. `[0, 1, 1, 2, 2]`는 평균 1.2가 중앙값 1보다 큰데 편차 세제곱의 평균으로 잰 왜도는 음수입니다.

## 이론 2. 퍼짐: 범위·분산·표준편차와 ddof

**범위**는 최댓값 − 최솟값입니다. **분산**은 평균과의 차(편차)를 제곱해 더한 값을 `N - ddof`로 나눈 것이고 **표준편차**는 그 제곱근이라 원래 단위입니다. 가진 데이터가 관심 대상 전체(모집단)이면 `ddof=0`, 더 큰 모집단에서 독립으로 뽑은 표본으로 그 분산을 추정하면 `ddof=1`입니다. NumPy의 `var`·`std` 기본값은 `ddof=0`이고 `statistics`는 `pvariance`·`pstdev`가 `ddof=0`, `variance`·`stdev`가 `ddof=1`이라, 분산이 0이 아니면 `np.var(x)`와 `statistics.variance(x)`는 다릅니다. `ddof=1`은 표본 크기가 2 이상이어야 하고(하나뿐이면 NumPy는 `nan`과 경고를 내고 `statistics.variance`·`stdev`는 `StatisticsError`를 일으킵니다) 이때 표본 분산은 모분산의 불편추정량(평균이 모분산과 같음)입니다. 표본 표준편차는 모표준편차가 양수이면 평균적으로 그보다 작아 불편이 아니고, 모집단의 모든 값이 같아 모표준편차가 0이면 표본 표준편차도 0입니다.

!!! warning "흔한 오해"
    `ddof=1`이 언제나 더 맞는 값은 아닙니다. 데이터가 전체이면 `ddof=0`입니다.

## 이론 3. 사분위수, IQR, 이상치

분위수는 정렬했을 때 비율 `q` 위치의 값이고 `np.quantile(x, 0.25)`(0~1)와 `np.percentile(x, 25)`(0~100)는 같은 값입니다. Q1·Q2·Q3은 1·2·3사분위수, **IQR**은 Q3 − Q1이고 Q2는 기본 `linear`에서 중앙값입니다(`1~8`에서 `"lower"`의 Q2는 4, 중앙값은 4.5). 위치가 데이터 사이이면 보간하는데 NumPy 기본 `method="linear"`는 위치 `(N-1)q`(0부터) 양옆 값을 직선으로 잇습니다. Q1은 `linear` 2.75, `"lower"` 2이고 `statistics.quantiles`의 기본 `exclusive`는 2.25(`method="inclusive"`가 NumPy 기본과 같음)이니 방법을 같이 밝힙니다.

값 하나가 Δ 변하면 평균은 정확히 Δ/N 움직입니다. 중앙값은 가운데 값(홀수 개이면 하나, 짝수 개이면 둘)이 아닌 값이 가운데 값을 넘지 않게 변하면 그대로이고, 넘거나 가운데 값 자체를 바꾸면 달라질 수 있습니다.

!!! warning "흔한 오해"
    중앙값은 이상치의 영향을 받지 않는다고 믿기 쉽지만 가운데를 넘나들면 달라집니다. `[0, 0, 100, 100, 100]`에서 100 하나를 -1000으로 바꾸면 중앙값이 100에서 0이 됩니다.

## 이론 4. 표준화: z-점수

`z = (x - 평균) / 표준편차`는 평균에서 표준편차 몇 개만큼 떨어졌는지로, 단위가 없어 척도가 다른 값을 견줍니다. 모평균·모표준편차를 알면 그 값을, 모르면 표본에서 추정한 평균과 표준편차(보통 `ddof=1`)를 쓰므로 어느 쪽인지 밝힙니다. 같은 데이터의 평균·표준편차로 표준화하면(표준편차가 0이 아닐 때) 결과의 평균은 0이고, 표준편차는 표준화에 쓴 것과 같은 `ddof`로 재면 1입니다. 알려진 모수로 하면 그렇지 않을 수 있고, 표준편차가 0이면 `nan`이나 `inf`와 경고가 납니다.

!!! warning "흔한 오해"
    표준화는 평균과 단위만 바꾸고 분포의 모양은 그대로라서, 정규분포가 아니던 데이터가 정규분포가 되지는 않습니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/numpy-run-intro.md"

```bash
python3 examples/data-science/stats-descriptive-statistics/demo.py
```

```python
--8<-- "examples/data-science/stats-descriptive-statistics/demo.py"
```

```text
--8<-- "examples/data-science/stats-descriptive-statistics/demo.expected"
```

확인할 것: 중앙값 75.0과 Q3 87.5는 데이터에 없고 이상치 뒤 평균만 150 늘었습니다.

## 직접 해 보기

뼈대의 `TODO` 세 곳을 채워 **점수 요약**을 완성합니다.

```python
--8<-- "examples/data-science/stats-descriptive-statistics/practice_starter.py"
```

1. 평균, 중앙값, 최빈값을 출력합니다.
2. 표본 표준편차와 Q1·Q3·IQR을 출력합니다.
3. 마지막 점수를 930으로 바꾼 복사본의 평균과 중앙값을 출력합니다.
4. 도전: `ddof=1`로 표준화한 값의 `np.std(z, ddof=1)`이 1에 가까운지 확인합니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/data-science/stats-descriptive-statistics/practice_solution.py"
    ```

    출력입니다. 원본 `scores`는 그대로입니다.

    ```text
    --8<-- "examples/data-science/stats-descriptive-statistics/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 5강 복습: `np.random.default_rng(5)`를 두 번 만들어 각각 `random(3)`을 처음 호출하면 두 결과는?"
    ??? success "정답과 해설"
        같은 NumPy 빌드와 환경에서는 같은 값입니다. 호출 순서나 인자가 달라지면 값이 달라질 수 있어 일치가 보장되지 않습니다.

??? question "Q2. 분산이 0이 아닌 같은 데이터에 `np.var(x)`와 `statistics.variance(x)`가 다른 값을 내는 이유는?"
    A) 반올림이 다르다  B) 나누는 수가 N과 N-1로 다르다  C) 한쪽은 표준편차다  D) 한쪽은 정렬한다

    ??? success "정답과 해설"
        **B**. NumPy 기본은 `ddof=0`(N으로 나눔)이고 `statistics.variance`는 `ddof=1`(N-1)입니다. `statistics.pvariance`가 NumPy 기본과 같습니다.

??? question "Q3. `np.percentile(np.arange(1, 9), 25)`는? `method="lower"`를 주면?"
    ??? success "정답과 해설"
        `linear`는 `2.75`, `"lower"`는 `2`입니다. 위치 `(8-1)×0.25 = 1.75`가 정수가 아니어서 `linear`는 2와 3 사이를 잇고 `lower`는 아래 값을 고릅니다.

??? question "Q4. `[60, 70, 70, 80, 90, 100]`의 가장 큰 값을 1000으로 바꾸면 평균과 중앙값은? 가장 작은 값 60을 1000으로 바꾸면 중앙값은?"
    ??? success "정답과 해설"
        앞의 경우 평균은 약 228.33(150 증가)이고 중앙값은 75.0 그대로입니다. 둘째 경우 값이 가운데를 넘어 중앙값이 85.0이 됩니다.

??? question "Q5. 표본 크기 2 이상에서 `ddof=1`의 표본 분산이 모분산의 불편추정량이면 `np.std(x, ddof=1)`도 모표준편차의 불편추정량인가?"
    ??? success "정답과 해설"
        모표준편차가 양수이면 아닙니다. 제곱근을 씌우면 평균적으로 작아져, 표준정규 표본을 2개씩 뽑으면 분산 평균은 약 1, 표준편차 평균은 약 0.80입니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 중앙값은 짝수 개이면 데이터에 없는 값일 수 있고, 최빈값은 여럿일 수 있다.
    2. NumPy `var`·`std`의 기본은 `ddof=0`이고 표본 추정이면 `ddof=1`이다.
    3. 표본 크기 2 이상이면 표본 분산(`ddof=1`)은 불편이고, 모표준편차가 양수일 때 표본 표준편차는 평균적으로 작아 불편이 아니다.
    4. 사분위수·IQR은 보간 방법(NumPy 기본 `linear`)에 따라 달라진다.
    5. 값 하나가 Δ 변하면 평균은 Δ/N 움직이고, 중앙값은 가운데 값이 아닌 값이 가운데 값을 넘지 않게 변하면 그대로다.

!!! failure "가장 흔한 실수 3가지"
    - 평균이 중앙값보다 크다는 이유만으로 치우침 방향을 단정한다.
    - `ddof`나 `method`를 밝히지 않고 다른 도구의 값과 비교한다.
    - 표준화와 다른 `ddof`로 표준편차를 재서 1이 아니라고 놀란다.

다음 강의: **09. 확률 기초와 시뮬레이션**

## 더 읽기

- [numpy.var 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.var.html)
- [numpy.quantile 레퍼런스](https://numpy.org/doc/stable/reference/generated/numpy.quantile.html)
- [Python 문서: statistics 모듈](https://docs.python.org/3/library/statistics.html)
