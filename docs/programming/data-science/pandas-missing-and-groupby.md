# 07. 결측치와 그룹 집계

!!! abstract "이 강의의 핵심 한 줄"
    결측값 `NaN`은 자기 자신과도 같지 않아 `isna`로 찾고, `dropna`·`fillna`는 기본값에서 원본을 두고 새 객체를 돌려준다. `groupby`는 키별로 나누고(분할) 집계하고(적용) 기본값에서 키를 인덱스로 한 결과로 합치며(결합), 합계·평균은 `NaN`을 건너뛴다.

예상 소요 45분 · 선행 지식 pandas 06강, NumPy 02강(`nan`) · 확인한 버전 Python 3.12, 3.13, 3.14, pandas는 `requirements-data.txt`의 고정 버전

## 이번 강의의 목표

- `isna`, `dropna`, `fillna`로 결측치를 찾고 처리한다.
- `groupby`와 `agg`로 그룹별 집계를 하고 결과의 인덱스와 `NaN`의 영향을 설명한다.
- `sort_values`, `value_counts`, 새 열을 쓰고 원본이 바뀌는 경우를 예측한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
import pandas as pd

s = pd.Series([1, None, 3])
print(s.sum(), s.mean(), s.dtype)
```

무엇이 출력될까요? 이론 1에서 확인하세요.

## 이론 1. 결측치 NaN

이 강의의 결측값은 실수·문자열 열의 `NaN`입니다(날짜의 `NaT`와 nullable dtype의 `pd.NA`는 다루지 않습니다). 숫자 열에 넣은 `None`도 `NaN`이 되어, 정수 목록에 결측을 섞으면 열이 `float64`가 됩니다. `NaN == NaN`은 거짓이라 `df["qty"] == float("nan")`은 모두 거짓이고, `isna()`(반대는 `notna()`)로 찾습니다. `sum`, `mean`, `max` 같은 집계는 기본으로 `NaN`을 건너뜁니다(`skipna=True`). `mean`은 `NaN`이 아닌 값의 개수(`count()`)로 나누고, 실수 열의 값이 모두 `NaN`이거나 비어 있으면 `sum`은 `0.0`(기본 `min_count=0`이고 `min_count=1`이면 `NaN`), `mean`은 `NaN`입니다. 예측 문제의 답은 `4.0 2.0 float64`입니다.

기본값에서 `dropna()`는 `NaN`이 하나라도 든 행을 뺀 **새** 표(`subset=`으로 볼 열을 정하고 남은 행의 레이블은 그대로)이고, `fillna(값)`은 `NaN`을 채운 **새** 객체입니다. 열마다 다르게는 `fillna({"qty": 0})`입니다. 결과를 변수로 받고, 원본을 직접 고치는 `inplace=True`는 쓰지 않습니다(`df["qty"].fillna(0, inplace=True)` 체인은 원본을 못 바꿉니다). 채워도 열은 `float64`입니다.

!!! warning "흔한 오해"
    `df.fillna(0)`만 쓰면 `df`가 바뀐다고 생각하기 쉽지만 결과를 버리는 것이라 `df`는 그대로입니다. 또 `NaN`을 `0`으로 채우면 건너뛰던 값이 `0`으로 세어져 평균이 달라질 수 있습니다.

## 이론 2. groupby: 분할-적용-결합

`df.groupby("shop")["qty"].sum()`은 세 단계입니다. **분할**: `shop` 값(키)마다 행을 나눕니다. **적용**: 조각마다 `qty`를 합합니다. **결합**: 키를 **인덱스**(기본 `as_index=True`)로 한 결과로 모읍니다. 키는 기본(`sort=True`)에서 정렬되고(`sort=False`면 처음 나온 순서), 열 하나는 `Series`, 목록은 `DataFrame`을 줍니다. 여러 집계는 `.agg(total=("qty", "sum"), avg=("price", "mean"))`처럼 결과 열 이름을 붙여 한 번에 합니다. 키가 인덱스이므로 열로 돌리려면 `reset_index()`(또는 `as_index=False`)를 씁니다.

집계는 `NaN`을 건너뛰어 실수 열의 값이 모두 `NaN`인 그룹의 합은 `0.0`, 평균은 `NaN`입니다. 그룹의 행 수는 `size()`, `NaN`이 아닌 값의 수는 `count()`입니다. 키가 `NaN`인 행은 기본(`dropna=True`)에서 어느 그룹에도 들어가지 않습니다. 행이 0개인 표에서 열 하나를 골라 집계하면 그룹이 없어 결과도 빈 `Series`입니다. 열을 고르지 않고 `groupby("shop").sum()`을 하면 문자열 열은 이어 붙고(`apple` + `kiwi`는 `applekiwi`) `mean()`은 문자열 열 때문에 `TypeError`입니다. 열을 먼저 고르거나 `numeric_only=True`를 줍니다.

!!! warning "흔한 오해"
    결과에 `shop` 열이 있다고 생각하기 쉽지만 기본값에서 `shop`은 인덱스라 `result["shop"]`은 `KeyError`입니다. `groupby`는 원본을 바꾸지 않고 새 결과를 만듭니다.

## 이론 3. 정렬, 개수, 새 열, 복사본

`sort_values("열")`은 기본값에서 정렬된 **새** 표이고 행 레이블은 행을 따라갑니다. `NaN`은 기본(`na_position="last"`)에서 오름차순·내림차순 모두 맨 뒤입니다. 한 열로 정렬할 때 동점의 원래 순서는 기본값에서 보장되지 않고 `kind="stable"`로 보장되며, 그때는 내림차순에서도 같은 값의 행이 원래 순서입니다. `Series.value_counts()`는 기본(`sort=True`)에서 값별 개수를 많은 순으로, 인덱스를 값으로 돌려주고 `NaN`은 기본으로 뺍니다(`dropna=False`면 포함).

`df["total"] = df["qty"] * df["price"]`는 **그 `df`에** 열을 더하고(같은 이름이 있으면 바꾸고), `df.assign(total=...)`는 새 표를 돌려줍니다. 고정한 pandas 3의 Copy-on-Write(고칠 때 복사) 규칙에서는 다른 객체에서 얻은 열(`df["qty"]`)·거른 표·슬라이스를 고쳐도 원본은 바뀌지 않습니다. 원본을 고치려면 `df.loc[마스크, "qty"] = 값`처럼 `loc` 한 번으로 지정하고, `df[마스크]["qty"] = 0` 같은 체인 대입은 원본을 바꾸지 못합니다(경고가 날 수 있습니다). 한편 `b = df`는 같은 객체에 이름을 하나 더 붙이므로 `b.loc[...] = 값`처럼 제자리로 고치면 `df`가 바뀝니다(`b = b.fillna(0)`은 `b`가 새 객체를 가리킬 뿐 `df`는 그대로입니다).

!!! warning "흔한 오해"
    `df[마스크]["qty"] = 0`이 원본을 고친다고 믿기 쉽지만 고쳐지지 않습니다. 또 `b = df`로 복사본을 만들었다고 믿기 쉽지만 같은 객체입니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/pandas-run-intro.md"

```bash
python3 examples/data-science/pandas-missing-and-groupby/demo.py
```

```python
--8<-- "examples/data-science/pandas-missing-and-groupby/demo.py"
```

```text
--8<-- "examples/data-science/pandas-missing-and-groupby/demo.expected"
```

확인할 것: 평균 `10.75`는 `43 / 4`이고 `C`는 합 `0.0`·평균 `NaN`이며, `col`을 고쳐도 `sales`는 그대로지만 `same`을 고치면 바뀝니다.

## 직접 해 보기

**성적 기록**의 `TODO` 세 곳을 채우세요.

```python
--8<-- "examples/data-science/pandas-missing-and-groupby/practice_starter.py"
```

1. 반별 `math` 평균(소수 첫째 자리)을 구합니다.
2. `math`가 `NaN`인 행의 수와 그 행을 뺀 표의 행 수를 구합니다.
3. 반별 `eng` 합계가 큰 순서의 반 이름을 구합니다.
4. 도전: `math + eng`인 `total`에서 `NaN`인 행의 수를 구합니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/data-science/pandas-missing-and-groupby/practice_solution.py"
    ```

    출력입니다.

    ```text
    --8<-- "examples/data-science/pandas-missing-and-groupby/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 6강 복습: 거른 표의 인덱스가 `0, 2, 4`일 때 `iloc[1]`은 어느 레이블의 행인가?"
    ??? success "정답과 해설"
        레이블 2의 행입니다. 레이블은 행을 따라가고 `iloc`의 1은 위치라 두 번째 행입니다.

??? question "Q2. `s = pd.Series([float("nan"), 2.0])`에서 `(s == float("nan")).sum()`은?"
    A) 0  B) 1  C) 2  D) 오류

    ??? success "정답과 해설"
        **A**. `NaN == NaN`은 거짓이라 모두 거짓입니다. `s.isna().sum()`은 1입니다.

??? question "Q3. 그룹 `C`의 실수 열 `qty`가 모두 `NaN`이면 `groupby("shop")["qty"]`의 `sum()`과 `mean()`은(기본값)?"
    A) 둘 다 `NaN`  B) `0.0`, `NaN`  C) 둘 다 `0.0`  D) 오류

    ??? success "정답과 해설"
        **B**. 집계는 `NaN`을 건너뛰어 합은 빈 합 `0.0`, 나눌 값이 없는 평균은 `NaN`입니다.

??? question "Q4. `df.fillna(0)`만 실행한 뒤 `df["qty"].isna().sum()`은 실행 전과 같은가?"
    ??? success "정답과 해설"
        같습니다. `fillna`는 기본값에서 새 객체를 돌려줄 뿐이라 `df = df.fillna(0)`처럼 결과를 받아야 `df`가 바뀝니다.

??? question "Q5. `col = df["qty"]; col.iloc[0] = 99` 뒤 `df`는 바뀌는가? `b = df; b.loc[0, "qty"] = 99`는?"
    ??? success "정답과 해설"
        앞은 바뀌지 않습니다(고정 버전의 Copy-on-Write). 뒤는 `b`가 `df`와 같은 객체를 제자리로 고치므로 바뀝니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `NaN == NaN`은 거짓이라 `isna()`로 찾고, 정수 목록에 `NaN`을 섞어 만든 열은 `float64`다.
    2. 집계는 기본으로 `NaN`을 건너뛰고, 실수 열이 모두 `NaN`이면 합은 `0.0`(기본 `min_count=0`), 평균은 `NaN`이다.
    3. `dropna`·`fillna`·`sort_values`·`assign`은 기본값에서 새 객체를 돌려주므로 결과를 받는다.
    4. `groupby`는 분할-적용-결합이고 기본값에서 키가 인덱스이며 정렬된다. 열을 먼저 고른다.
    5. 원본을 고치려면 `loc` 한 번의 대입이고, 체인 대입은 원본을 못 바꾸며, `b = df`는 같은 객체다.

!!! failure "가장 흔한 실수 3가지"
    - `NaN`을 `== np.nan`으로 찾는다.
    - `df.fillna(0)`의 결과를 받지 않고 `df`가 바뀌었다고 믿는다.
    - `groupby` 결과의 키를 `result["shop"]`으로 꺼낸다.

다음 강의: **08. 기술통계: 중심과 퍼짐**

그룹 집계는 [18. 표 합치기와 피벗](pandas-combining-and-pivoting.md)에서 지역과 주문 경로로 다시 연습합니다.

## 더 읽기

- [pandas 공식 문서: 결측 데이터 다루기](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas 공식 문서: groupby](https://pandas.pydata.org/docs/user_guide/groupby.html)
- [pandas 공식 문서: Copy-on-Write](https://pandas.pydata.org/docs/user_guide/copy_on_write.html)
- [pandas.DataFrame.sort_values 레퍼런스](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html)
