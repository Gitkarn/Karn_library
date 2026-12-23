# 18. 표 합치기와 피벗

!!! abstract "이 강의의 핵심 한 줄"
    같은 종류의 행은 `concat`으로 쌓고, 주문에 고객 정보를 붙일 때는 `merge`로 키를 맞춘 뒤 행 수와 합계를 확인한다. `pivot_table`은 여러 행을 한 칸으로 집계하며, 빈 칸에는 데이터가 빠진 이유를 확인한 뒤 값을 채운다.

예상 소요 45분 · 선행 지식 [06. pandas 첫걸음](pandas-series-and-dataframe.md), [07. 결측치와 그룹 집계](pandas-missing-and-groupby.md) · 확인한 버전 Python 3.12, 3.13, 3.14, pandas는 `requirements-data.txt`의 고정 버전

## 이번 강의의 목표

- 같은 열을 가진 주문 내역 두 개를 쌓고 주문 수와 금액 합계를 확인한다.
- `inner`와 `left` 병합의 결과를 예측하고 고객 키의 중복을 막는다.
- 지역과 주문 경로로 피벗 표를 만들고 빈 칸과 금액 0을 구분한다.

## 먼저 예측해 보기

--8<-- "snippets/lesson/predict-intro.md"

가상 주문 표의 한 행은 주문 한 건, 고객 표의 한 행은 고객 한 명입니다.

| 날짜 | 주문 번호 | 고객 번호 | 경로 | 금액 |
|---|---|---|---|---:|
| 첫째 날 | O1 | C1 | web | 20 |
| 첫째 날 | O2 | C2 | store | 0 |
| 둘째 날 | O3 | C1 | web | 30 |
| 둘째 날 | O4 | C3 | store | 40 |
| 둘째 날 | O5 | C9 | web | 10 |

| 고객 번호 | 지역 |
|---|---|
| C1 | North |
| C2 | South |
| C3 | North |
| C4 | South |

```python
import pandas as pd

orders = pd.DataFrame({"customer_id": ["C1", "C9"], "amount": [20, 10]})
customers = pd.DataFrame({"customer_id": ["C1"], "region": ["North"]})
matched = orders.merge(customers, on="customer_id", how="inner")
print(len(matched), matched["amount"].sum())
```

O1과 O5만 남긴 이 코드에서 어떤 주문이 빠지고 행 수와 합계는 어떻게 바뀔까요?

## 이론 1. 같은 열의 주문을 쌓기

`pd.concat([day1, day2], ignore_index=True)`는 기본 축(`axis=0`)을 따라 첫째 날 2행 아래 둘째 날 3행을 붙입니다. 합친 표는 5행, 금액 합은 100입니다. pandas는 열 **이름**을 맞춥니다. 둘째 날 표에 `channel`이 빠졌다면 그날 행의 해당 칸에 결측값이 생깁니다. 쌓기 전에 열 이름과 금액 단위를 확인합니다.

`ignore_index=True`는 결과의 행 레이블을 0부터 새로 매깁니다. 같은 표를 두 번 붙이면 주문도 두 번 들어갑니다. 주문 번호가 고유한지는 `orders["order_id"].is_unique`로 확인합니다.

!!! warning "흔한 오해"
    행 레이블이 0부터 차례로 붙어 있어도 주문 번호는 중복될 수 있습니다. 새 인덱스는 행을 식별하는 업무 규칙까지 검사해 주지 않습니다.

## 이론 2. 고객 번호로 주문에 지역 붙이기

`merge(..., on="customer_id")`는 고객 번호가 같은 행을 짝짓습니다. `how="inner"`는 짝이 있는 주문만 남깁니다. 예측 코드에서는 O1만 남아 `1 20`을 출력합니다. 전체 주문에서는 C9의 O5가 빠져 4행, 합계 90이 됩니다. `how="left"`는 왼쪽 주문을 모두 남겨 5행, 합계 100이고, O5의 지역에는 결측값이 들어갑니다. 주문이 없는 C4는 두 결과에 모두 나타나지 않습니다. 고객을 찾지 못한 주문은 `indicator=True`로 추가한 `_merge` 열에서 `left_only`로 찾습니다.

주문 한 건에 고객 한 명만 붙어야 하므로 주문 쪽 C1 반복은 허용하고 고객 쪽 번호는 고유해야 합니다. 고객 표에 C1을 한 줄 더 넣으면 O1과 O3이 각각 두 줄로 늘어납니다. 검증 없이 왼쪽 병합하면 7행에 합계는 100 + 20 + 30 = 150입니다. `validate="many_to_one"`을 지정하면 오른쪽 키가 중복될 때 `MergeError`가 발생합니다. 중복의 원인을 확인하고 고객 한 명당 한 줄이 되도록 원본을 정리합니다.

!!! warning "흔한 오해"
    왼쪽 병합은 주문을 빠뜨리지 않지만, 오른쪽에서 짝이 여럿이면 주문을 늘립니다. 합계와 행 수가 같아도 연결이 완전한지 보려면 `left_only`를 확인합니다. 실제 표의 키가 비어 있다면 pandas는 양쪽의 결측 키도 서로 매칭할 수 있으므로 병합 전에 `isna()`로 확인합니다.

## 이론 3. 지역과 경로로 합계를 피벗하기

피벗 표의 행은 `index="region"`, 열은 `columns="channel"`로 정합니다. 한 칸에 들어갈 입력값은 `values="amount"`, 계산은 `aggfunc="sum"`입니다. [07강](pandas-missing-and-groupby.md)의 그룹 집계를 두 키로 하고 한 키를 열로 펼친 모양입니다. North의 web 칸에는 O1과 O3이 함께 들어가 50입니다. `aggfunc`를 생략하면 평균이라 이 칸은 25가 됩니다. 단순히 모양을 바꾸는 `pivot`은 같은 지역·경로 조합에 값이 여러 개면 오류가 납니다.

South의 store에는 금액 0인 주문 O2가 있고, web에는 주문 기록이 없어 `NaN`입니다. O5는 금액이 있고 지역을 모릅니다. 지역을 `Unknown`으로 표시해 O5의 10을 남깁니다. 지역을 비워 두면 기본 `dropna=True`에서 O5가 집계에서 빠집니다.

!!! warning "흔한 오해"
    집계 전에 금액의 결측을 `fillna(0)`으로 채우면 0도 집계에 들어가 피벗 셀의 유효값 개수와 평균이 달라질 수 있습니다. 반면 `fill_value=0`은 집계 후 피벗 결과의 빈 칸을 채워 그 표로 하는 후속 계산에 영향을 줍니다.

## 예시 따라가기

--8<-- "snippets/lesson/example-intro.md"

--8<-- "snippets/lesson/pandas-run-intro.md"

```bash
python3 examples/data-science/pandas-combining-and-pivoting/demo.py
```

```python
--8<-- "examples/data-science/pandas-combining-and-pivoting/demo.py"
```

```text
--8<-- "examples/data-science/pandas-combining-and-pivoting/demo.expected"
```

피벗 합계는 왼쪽 병합과 같은 100입니다. `web` 열은 지역별 합계 50, `NaN`, 10이라 `count()`는 2, `mean()`은 30입니다. `fill_value=0`을 주면 각각 3과 20이 됩니다. 이때 평균을 내는 단위는 피벗의 지역별 합계 셀입니다.

## 직접 해 보기

두 시간대의 연습 기록을 합쳐 팀별 참여 시간을 살펴보세요. 저장소 루트에서 뼈대를 실행하며 TODO를 채웁니다.

```python
--8<-- "examples/data-science/pandas-combining-and-pivoting/practice_starter.py"
```

1. 두 로그를 아래로 이어 붙이고 행 수와 `minutes` 합계를 출력합니다.
2. 회원당 팀 하나를 가정하고 왼쪽 병합에서 이를 검사합니다. 팀이 매칭되지 않은 회원 번호를 출력합니다.
3. 팀을 행, 시간대를 열로 두고 참여 시간 평균을 구합니다. 매칭되지 않은 팀은 `Unknown`에 남기고, 관측이 없는 칸은 비워 둡니다.

??? success "예시 답안"
    ```python
    --8<-- "examples/data-science/pandas-combining-and-pivoting/practice_solution.py"
    ```

    ```text
    --8<-- "examples/data-science/pandas-combining-and-pivoting/practice_solution.expected"
    ```

    A팀 오후 칸은 두 기록의 평균 `(30 + 50) / 2 = 40`입니다. B팀 오후에는 기록이 없고, M3은 팀 정보만 없으므로 15분이 Unknown의 오후 칸에 남습니다.

## 확인 퀴즈

--8<-- "snippets/lesson/quiz-intro.md"

??? question "Q1. 17강 복습. 행렬 `[[1, 2], [2, 4]]`의 역행렬은 존재하나요?"
    ??? success "정답과 해설"
        존재하지 않습니다. 두 번째 행이 첫 번째 행의 두 배이고 행렬식은 `1 × 4 − 2 × 2 = 0`입니다.

??? question "Q2. O1 한 건이 든 표를 자기 자신과 `concat`하고 `ignore_index=True`를 주면?"
    A) 1행만 남는다  B) 행 레이블 0, 1에 O1이 각각 남는다  C) O1이 O2로 바뀐다  D) 오류가 난다

    ??? success "정답과 해설"
        **B**. 행 레이블만 새로 붙고 두 주문 행은 그대로 남습니다.

??? question "Q3. O1, O3, O5만 고객 표와 병합하면 inner와 left 각각의 행 수와 금액 합계는?"
    ??? success "정답과 해설"
        inner는 2행에 50, left는 3행에 60입니다. 금액 10인 O5는 고객 번호 C9와 짝이 없어 inner에서 빠집니다.

??? question "Q4. 고객 표에 C1이 두 줄 들어가면 왼쪽 병합에서 O1과 O3은 어떻게 되나요?"
    ??? success "정답과 해설"
        검증을 생략하면 각각 두 줄로 늘어납니다. `validate="many_to_one"`은 고객 표의 중복 키를 발견해 `MergeError`를 냅니다.

??? question "Q5. South의 store가 0이고 web이 NaN일 때 각 칸은 어떤 기록을 뜻하나요?"
    ??? success "정답과 해설"
        store에는 금액 0인 주문이 있고 web에는 해당 조합의 주문이 없습니다.

## 한 장 요약

!!! success "기억할 것 5가지"
    1. 같은 종류의 행을 쌓을 때 `concat`을 쓰고 열 이름을 확인한다.
    2. `inner`는 양쪽에서 매칭된 키만 남기고 `left`는 왼쪽 행을 보존한다.
    3. 고객당 한 줄이어야 하면 `validate="many_to_one"`으로 병합을 검사한다.
    4. 병합 전후 행 수와 합계에 더해 `_merge`에서 짝이 없는 주문을 확인한다.
    5. 피벗의 행·열·값·집계 함수를 정하고 결측이 생긴 이유를 살핀다.

!!! failure "가장 흔한 실수 3가지"
    - `ignore_index=True`를 주문 중복 제거에 쓴다.
    - 병합할 키가 중복될 때 금액이 여러 번 더해지는 것을 놓친다.
    - 매칭 실패나 관측이 없는 칸을 확인하기 전에 0으로 채운다.

이전 강의 · [17. 선형대수 요약: 역행렬·고유값·SVD](math-linear-algebra-summary.md)

다음 강의 · [19. 머신러닝이란](ml-what-is-machine-learning.md)

## 더 읽기

- [pandas.concat 레퍼런스](https://pandas.pydata.org/docs/reference/api/pandas.concat.html)
- [pandas.DataFrame.merge 레퍼런스](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)
- [pandas.pivot_table 레퍼런스](https://pandas.pydata.org/docs/reference/api/pandas.pivot_table.html)
