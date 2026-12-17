# 결측치 찾기·처리, groupby 집계, 정렬, 개수 세기, 새 열, 원본이 바뀌는 경우
import pandas as pd

sales = pd.DataFrame({
    "shop": ["A", "B", "A", "B", "C", "A"],
    "item": ["apple", "pear", "kiwi", "apple", "pear", "pear"],
    "qty": [12, 7, None, 9, None, 15],  # None은 숫자 열에서 NaN이 되고 열은 float64가 된다
    "price": [3.5, 4.0, 2.5, None, 6.0, 4.0],
})
print(sales.to_string())
print(float("nan") == float("nan"), sales["qty"].isna().tolist())  # NaN은 자기 자신과도 같지 않다
print(sales.isna().sum().to_dict())  # 열별 결측 수
print(sales["qty"].sum(), sales["qty"].mean(), sales["qty"].count())  # NaN을 건너뛴다: 43/4, 개수는 4

clean = sales.dropna()  # NaN이 든 행을 뺀 새 표
filled = sales.fillna({"qty": 0})  # qty의 NaN만 0으로 채운 새 표
print(len(sales), len(clean), clean.index.tolist())
print(filled["qty"].tolist(), int(sales["qty"].isna().sum()))  # 원본 sales는 그대로다

qty_by_shop = sales.groupby("shop")["qty"]  # 분할: shop 값마다 나눈다
print(qty_by_shop.sum().to_dict(), qty_by_shop.mean().to_dict())  # 적용·결합: 키가 인덱스인 Series. C는 합 0.0, 평균 NaN
summary = sales.groupby("shop").agg(total=("qty", "sum"), avg_price=("price", "mean"), rows=("item", "size")).reset_index()
print(summary.round(2).to_string())  # 결과 열 이름은 agg에 쓴 이름이고 reset_index()로 shop이 열로 돌아온다
print(summary.sort_values("avg_price", ascending=False)["shop"].tolist())  # 평균 가격이 큰 순서(새 표를 돌려준다)
print(sales["item"].value_counts().to_dict())  # 값별 개수, 많은 것부터

with_total = filled.assign(total=filled["qty"] * filled["price"])  # assign은 열이 더해진 새 표
print(with_total.to_string(), sales.columns.tolist())

col = sales["qty"]
col.iloc[0] = 99  # 꺼낸 열을 고쳐도 sales는 그대로다
print(sales.loc[0, "qty"], col.iloc[0])
same = sales  # 대입은 복사가 아니라 같은 객체에 이름을 하나 더 붙인다
same.loc[same["qty"].isna(), "qty"] = 0  # 마스크와 열을 loc 한 번에 지정하면 원본이 바뀐다
print(sales["qty"].tolist())
