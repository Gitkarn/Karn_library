# 06. pandas 첫걸음: Series와 DataFrame

!!! abstract "이 강의의 핵심 한 줄"
    `Series`는 레이블(인덱스)이 붙은 1차원 값, `DataFrame`은 열마다 dtype이 하나인 2차원 표다. 행은 레이블로 고르는 `loc`(앞에서 뒤로 가는 슬라이스는 끝 레이블까지 포함)와 위치로 고르는 `iloc`(끝 제외)로 고르고, 조건은 비교마다 괄호를 친 `&`·`|`·`~`로 합친다.

예상 소요 40분 · 선행 지식 NumPy 01~05강(특히 02강 마스크) · 확인한 버전 Python 3.12, 3.13, 3.14, pandas는 `requirements-data.txt`의 고정 버전

## 이번 강의의 목표

- `Series`와 `DataFrame`을 만들고 `head`, `shape`, `dtypes`, `info`로 읽는다.
- 열을 고르고 `loc`와 `iloc`의 차이(레이블 대 위치, 끝 포함 대 제외)를 설명한다.
- 불리언 마스크로 행을 거르고 `&`, `|`, `~`와 괄호를 바르게 쓴다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

```python
import pandas as pd

s = pd.Series([10, 20, 30, 40], index=["a", "b", "c", "d"])
print(s.loc["a":"c"].tolist(), s.iloc[0:2].tolist())
```

무엇이 출력될까요? 이론 2에서 확인하세요.

## 이론 1. Series와 DataFrame

**pandas**는 표 데이터를 다루는 외부 라이브러리입니다. **`Series`**는 값마다 **인덱스**(레이블)가 붙은 1차원 데이터, **`DataFrame`**은 행 인덱스와 열 이름이 있는 2차원 표이고 열 하나가 `Series`입니다(이 강의의 표는 행 레이블·열 이름이 고유하다고 가정합니다. 겹치면 `DataFrame`이 나올 수 있습니다). NumPy 배열은 전체가 한 dtype이지만 DataFrame은 열 안만 같으면 되고, 숫자 열은 `to_numpy()`로 NumPy 배열이 됩니다. 목록으로 만들며 인덱스를 주지 않으면 `0, 1, 2…`가 붙지만 위치가 아니라 **레이블**이며 `"mon"` 같은 문자열도 쓸 수 있습니다.

`pd.DataFrame({"열 이름": 값 목록, …})`으로 만들고 목록 길이가 다르면 `ValueError`입니다. `head(n)`은 앞 `n`행(기본 5, 모자라면 있는 만큼), `shape`는 `(행 수, 열 수)`, `dtypes`는 열별 dtype, `info()`는 작은 표에서 열마다 비어 있지 않은 값의 수와 dtype을 출력하고, 아주 큰 표는 일부를 생략하며(`show_counts=True`로 값의 수를 강제) 어느 경우든 `None`을 돌려줍니다. 값이 모두 문자열인 열의 dtype은 고정한 pandas 3에서 `str`, 옛 버전에서는 `object`로 보이고 숫자가 섞여도 `object`입니다.

!!! warning "흔한 오해"
    두 `Series`를 더하면 같은 위치끼리 더한다고 생각하기 쉽지만 **레이블이 같은 것끼리** 짝지어 계산하고, 한쪽에만 있는 레이블의 결과는 `NaN`입니다. 인덱스가 같으면 순서대로 더한 것과 같습니다.

## 이론 2. 열 고르기, loc, iloc

`df["qty"]`는 열 하나(`Series`), `df[["item", "qty"]]`는 이름 목록을 넣어 `DataFrame`을 돌려줍니다. 행은 `loc`와 `iloc`로 고릅니다. **`df.loc[행, 열]`**은 **레이블**로 고르며 슬라이스 `a:b`는 `a`가 `b`보다 앞(또는 같은 위치)이면 **끝 `b`의 행까지 포함**하고(`b`가 앞이면 빈 표, 순서가 섞인 인덱스에서 없는 `b`는 `KeyError`), 없는 레이블 하나도 `KeyError`입니다. **`df.iloc[행, 열]`**은 0부터 센 **위치**로 고르며 슬라이스는 파이썬처럼 끝을 포함하지 않고, 범위를 벗어난 위치 하나는 `IndexError`입니다. 행 레이블이 고유할 때 행 하나만 주면(`df.loc[1]`) `Series`, 목록이면(`df.loc[[1]]`) `DataFrame`입니다.

기본 인덱스에서는 레이블과 위치가 같아서 `df.loc[1:2]`는 2행, `df.iloc[1:2]`는 1행입니다. 행을 거르거나 정렬하면 레이블은 행을 따라가고 위치는 새로 매겨집니다. 예시의 `big`은 레이블이 `0, 2, 4`라서 `big.loc[2]`는 레이블 2인 `kiwi`, `big.iloc[2]`는 세 번째 행 `grape`입니다. 예측 문제의 답은 `[10, 20, 30] [10, 20]`입니다.

!!! warning "흔한 오해"
    기본 인덱스에서 `loc[1:3]`을 `iloc[1:3]`처럼 2행이라 읽기 쉽지만 `loc`는 레이블 3까지 포함해 3행입니다. `df["item", "qty"]`는 `KeyError`입니다. `[]`에 정수 슬라이스(`df[0:2]`)를 주면 정수 레이블이어도 위치로 자르니, 행은 `loc`와 `iloc`로 씁니다.

## 이론 3. 불리언 마스크로 거르기

`df["qty"] >= 10`은 같은 인덱스를 가진 불리언 `Series`(마스크)입니다. `df[마스크]`는 참인 행만 모은 새 `DataFrame`이고 인덱스 레이블이 그대로 남습니다. 참이 하나도 없어도 오류가 아니라 행이 0개이고 열은 그대로인 표입니다. 조건은 `&`(그리고), `|`(또는), `~`(아님)로 합치고 비교마다 괄호를 칩니다. `&`가 `>=`·`==`보다 먼저 계산되므로 `df["qty"] >= 10 & df["shop"] == "A"`는 `10 & df["shop"]`부터 묶여, `shop`이 문자열 열이면 `TypeError`입니다. `and`, `or`, `not`은 `Series`를 참·거짓 하나로 바꾸지 못해 `ValueError`입니다(원소가 하나여도 같습니다).

!!! warning "흔한 오해"
    괄호를 빼면 늘 오류가 난다고 믿기 쉽지만 `s > 10 & 20`은 `s > (10 & 20)`, 곧 `s > 0`이라 오류 없이 의도와 다른 결과가 나옵니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/pandas-run-intro.md"

```bash
python3 examples/data-science/pandas-series-and-dataframe/demo.py
```

```python
--8<-- "examples/data-science/pandas-series-and-dataframe/demo.py"
```

```text
--8<-- "examples/data-science/pandas-series-and-dataframe/demo.expected"
```

확인할 것: `info()`는 dtype 이름이 버전마다 달라 싣지 않았으니 직접 실행해 보세요. `big`의 인덱스는 `0, 2, 4`이고 `big.loc[2, "item"]`과 `big.iloc[1, 0]`은 같은 행입니다. `loc[1:2]`는 두 행, `iloc[1:2]`는 한 행이며, 마지막 줄은 계산된 `y`·`z`의 값과 `NaN`의 수입니다. 두 `Series`에 모두 있는 `y`와 `z`만 계산되고 한쪽에만 있는 `x`와 `w`는 `NaN`이라 2개입니다.

## 직접 해 보기

**날씨 기록**을 완성합니다. 행 레이블이 요일 이름입니다. 뼈대의 `TODO` 세 곳을 채우세요.

```python
--8<-- "examples/data-science/pandas-series-and-dataframe/practice_starter.py"
```

1. `temp`가 22 이상인 요일의 이름을 출력합니다.
2. `rain`이 0이고 `temp`가 20 이상인 날의 수를 출력합니다.
3. `tue`부터 `thu`까지의 `temp`를 `loc`로, 같은 결과를 `iloc`로 구합니다.
4. 도전: 조건에 맞는 행이 없으면 오류인지 `shape`로 확인합니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/data-science/pandas-series-and-dataframe/practice_solution.py"
    ```

    출력입니다.

    ```text
    --8<-- "examples/data-science/pandas-series-and-dataframe/practice_solution.expected"
    ```

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. NumPy 2강 복습: `a = np.array([1, 2, 3, 4])`에서 `a[(a > 1) & (a < 4)]`는?"
    ??? success "정답과 해설"
        `[2 3]`. 비교마다 괄호를 친 `&`가 요소별로 "1보다 크고 4보다 작음"을 만들고. pandas도 같습니다.

??? question "Q2. 기본 인덱스의 5행 `df`에서 `len(df.loc[1:3])`과 `len(df.iloc[1:3])`은?"
    A) 2, 2  B) 3, 2  C) 3, 3  D) 2, 3

    ??? success "정답과 해설"
        **B**. `loc`는 끝 레이블 3을 포함해 3행이고 `iloc`는 위치 3을 포함하지 않아 2행입니다.

??? question "Q3. `big`의 인덱스가 `0, 2, 4`일 때 `big.loc[2, "item"]`과 `big.iloc[2, 0]`은 같은 값인가?"
    ??? success "정답과 해설"
        다릅니다(`kiwi`와 `grape`). `loc`의 2는 레이블, `iloc`의 2는 세 번째 위치이고 거른 표의 레이블은 행을 따라가기 때문입니다.

??? question "Q4. 열 이름이 고유한 `df`에서 `df["qty"]`와 `df[["qty"]]`의 타입은?"
    A) 둘 다 `Series`  B) 둘 다 `DataFrame`  C) `Series`, `DataFrame`  D) `DataFrame`, `Series`

    ??? success "정답과 해설"
        **C**. 이름 하나는 열 하나(`Series`)이고, 이름 목록은 열이 하나뿐이어도 `DataFrame`입니다.

??? question "Q5. `df[(df["qty"] >= 10) and (df["shop"] == "A")]`가 `ValueError`인 이유와 고치는 법은?"
    ??? success "정답과 해설"
        `and`는 마스크 `Series`를 참·거짓 하나로 바꾸려 하는데 `Series`의 진릿값은 하나로 정해지지 않습니다(원소가 하나여도 같습니다). 원소별 `&`로 바꿔 `df[(df["qty"] >= 10) & (df["shop"] == "A")]`로 씁니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. `Series`는 인덱스가 붙은 1차원, `DataFrame`은 열마다 dtype이 하나인 2차원 표이고 읽기는 `head`·`shape`·`dtypes`·`info`다.
    2. 인덱스는 위치가 아니라 레이블이고, 두 `Series`의 연산은 레이블이 같은 것끼리 짝짓는다(없으면 `NaN`).
    3. `loc`는 레이블이고 앞에서 뒤로 가는 슬라이스는 끝 레이블까지 포함하며, `iloc`는 위치·끝 제외다.
    4. 거르면 레이블은 행을 따라가므로 레이블과 위치가 어긋나 `loc[2]`와 `iloc[2]`가 달라질 수 있다.
    5. 조건은 `(비교) & (비교)`, `|`, `~`이고 `and`·`or`·`not`은 `ValueError`다.

!!! failure "가장 흔한 실수 3가지"
    - `loc[a:b]`를 `iloc[a:b]`처럼 끝을 빼고 읽는다.
    - 괄호 없이 `&`를 쓰거나 `and`를 쓴다.
    - 거른 뒤에도 레이블이 위치와 같다고 믿는다.

다음 강의: **07. 결측치와 그룹 집계**

## 더 읽기

- [pandas 공식 문서: 10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html)
- [pandas 공식 문서: 인덱싱과 데이터 선택](https://pandas.pydata.org/docs/user_guide/indexing.html)
- [pandas.DataFrame.loc 레퍼런스](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html)
- [pandas.DataFrame.iloc 레퍼런스](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html)
