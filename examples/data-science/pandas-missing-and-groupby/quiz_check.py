# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
import warnings

import numpy as np
import pandas as pd

nan = float("nan")


def make():
    return pd.DataFrame({
        "shop": ["A", "B", "A", "B", "C", "A"],
        "item": ["apple", "pear", "kiwi", "apple", "pear", "pear"],
        "qty": [12, 7, None, 9, None, 15],
        "price": [3.5, 4.0, 2.5, None, 6.0, 4.0],
    })


sales = make()
big = pd.DataFrame({"v": [1, 2, 3, 4, 5]}).loc[[0, 2, 4]]
assert big.index.tolist() == [0, 2, 4] and big.iloc[1].name == 2  # Q1: 6강 복습

# 이론 1: NaN, isna, 집계
s = pd.Series([1, None, 3])
assert (s.sum(), s.mean(), str(s.dtype)) == (4.0, 2.0, "float64")  # 예측 문제
assert pd.Series([1, 2, 3]).dtype.kind == "i" and pd.Series([1, np.nan, 3]).dtype == np.float64  # NaN이 들어가면 float
assert sales["qty"].dtype == np.float64
try:
    sales["qty"].astype("int64")
    raise SystemExit("NaN이 있는 열은 int64로 바꿀 수 없어야 한다")
except ValueError:
    pass
assert nan != nan and not (nan == nan) and (sales["qty"] == nan).sum() == 0  # Q2
q2 = pd.Series([nan, 2.0])
assert (q2 == nan).sum() == 0 and q2.isna().sum() == 1  # Q2 그대로
assert pd.Series(["a", None]).isna().tolist() == [False, True]  # 문자열 열의 결측도 isna로 찾는다
assert sales["qty"].isna().tolist() == [False, False, True, False, True, False] and sales["qty"].notna().sum() == 4
assert sales.isna().sum().to_dict() == {"shop": 0, "item": 0, "qty": 2, "price": 1}
assert sales["qty"].sum() == 43 and sales["qty"].mean() == 10.75 == 43 / sales["qty"].count() and sales["qty"].count() == 4 and len(sales) == 6
assert np.isnan(sales["qty"].sum(skipna=False))
allnan = pd.Series([nan, nan])
assert allnan.sum() == 0 and np.isnan(allnan.mean()) and np.isnan(allnan.sum(min_count=1))  # 모두 NaN이면 합 0, 평균 NaN
empty = pd.Series([], dtype="float64")
assert empty.sum() == 0 and np.isnan(empty.mean())
assert pd.Series([], dtype="int64").sum() == 0 and pd.Series([], dtype="int64").sum().dtype.kind == "i"  # 정수 열이면 0.0이 아니라 정수 0
assert pd.Series([0.0, nan]).mean() == 0.0 == pd.Series([0.0, nan]).fillna(0).mean()  # 채워도 평균이 같을 수 있다
assert (sales["qty"] >= 10).tolist() == [True, False, False, False, False, True]  # NaN과의 비교는 거짓
assert sales[~(sales["qty"] >= 10)].index.tolist() == [1, 2, 3, 4] and sales[sales["qty"] < 10].index.tolist() == [1, 3]  # ~(>=)는 <와 다르다

dropped = sales.dropna()
assert dropped.index.tolist() == [0, 1, 5] and len(sales) == 6 and sales["qty"].isna().sum() == 2  # 새 객체, 원본 그대로
assert sales.dropna(subset=["qty"]).index.tolist() == [0, 1, 3, 5] and sales.dropna(how="all").shape == (6, 4)
filled = sales.fillna({"qty": 0})
assert filled is not sales and filled["qty"].tolist() == [12, 7, 0, 9, 0, 15] and sales["qty"].isna().sum() == 2
assert filled["qty"].dtype == np.float64  # 채워도 float64로 남는다
assert sales["qty"].fillna(sales["qty"].mean()).tolist() == [12, 7, 10.75, 9, 10.75, 15]
assert abs(filled["qty"].mean() - 43 / 6) < 1e-12 and sales["qty"].mean() == 10.75  # 0으로 채우면 평균이 달라진다
sales.dropna()
sales.fillna(0)
assert sales["qty"].isna().sum() == 2  # 결과를 받지 않으면 원본은 그대로
direct = make()
direct.fillna({"qty": 0}, inplace=True)
assert direct["qty"].isna().sum() == 0  # inplace=True는 원본을 직접 고친다(쓰지 않을 뿐)
with warnings.catch_warnings(record=True):  # 체인에서의 inplace는 원본을 바꾸지 못한다(경고는 버린다)
    warnings.simplefilter("always")
    tmp = make()
    tmp["qty"].fillna(0, inplace=True)
    assert tmp["qty"].isna().sum() == 2

# 이론 2: groupby
g = sales.groupby("shop")["qty"]
res = g.sum()
assert isinstance(res, pd.Series) and res.to_dict() == {"A": 27.0, "B": 16.0, "C": 0.0} and res.index.name == "shop" and res.name == "qty"
assert res.index.tolist() == sorted(res.index) and sales.groupby("shop", sort=False)["qty"].sum().index.tolist() == ["A", "B", "C"]
shuffled = pd.DataFrame({"k": ["b", "a", "c", "a"], "v": [1, 2, 3, 4]})
assert shuffled.groupby("k")["v"].sum().index.tolist() == ["a", "b", "c"] and shuffled.groupby("k", sort=False)["v"].sum().index.tolist() == ["b", "a", "c"]
assert g.mean()["A"] == 13.5 and np.isnan(g.mean()["C"]) and g.count().to_dict() == {"A": 2, "B": 2, "C": 0} and g.size().to_dict() == {"A": 3, "B": 2, "C": 1}  # Q3
assert sales.groupby("shop")["qty"].agg(["sum", "mean"]).columns.tolist() == ["sum", "mean"]
named = sales.groupby("shop").agg(total=("qty", "sum"), avg_price=("price", "mean"), rows=("item", "size"))
assert named.columns.tolist() == ["total", "avg_price", "rows"] and named.index.name == "shop" and named["rows"].tolist() == [3, 2, 1]
assert abs(named.loc["A", "avg_price"] - 10 / 3) < 1e-12 and named.loc["C", "avg_price"] == 6.0
try:
    named["shop"]
    raise SystemExit("shop은 열이 아니라 인덱스여야 한다")
except KeyError:
    pass
back = named.reset_index()
assert back is not named and back["shop"].tolist() == ["A", "B", "C"] and named.index.name == "shop"
assert isinstance(sales.groupby("shop")[["qty", "price"]].sum(), pd.DataFrame)
keyed = sales.copy()
keyed.loc[0, "shop"] = None
assert keyed.groupby("shop")["qty"].sum().to_dict() == {"A": 15.0, "B": 16.0, "C": 0.0}  # NaN 키의 행은 어느 그룹에도 없다
assert keyed.groupby("shop", dropna=False)["qty"].sum().shape == (4,)
assert sales.groupby("shop").sum()["item"].tolist() == ["applekiwipear", "pearapple", "pear"]  # 열을 안 고르면 문자열이 이어 붙는다
try:
    sales.groupby("shop").mean()
    raise SystemExit("문자열 열이 있으면 mean은 TypeError여야 한다")
except TypeError:
    pass
assert sales.groupby("shop").sum(numeric_only=True).columns.tolist() == ["qty", "price"]
none = sales.iloc[0:0]
assert none.groupby("shop").sum(numeric_only=True).shape == (0, 2)  # 열을 고르지 않으면 빈 DataFrame
asg = sales.groupby("shop", as_index=False)["qty"].sum()
assert asg.columns.tolist() == ["shop", "qty"] and asg.index.tolist() == [0, 1, 2]  # as_index=False면 키가 열
assert none.shape == (0, 4) and none.groupby("shop")["qty"].sum().shape == (0,) and none["qty"].sum() == 0 and np.isnan(none["qty"].mean())  # 빈 표

# 이론 3: 정렬, 개수, 새 열, 복사
by_qty = sales.sort_values("qty")
assert by_qty.index.tolist() == [1, 3, 0, 5, 2, 4] and sales.index.tolist() == [0, 1, 2, 3, 4, 5]  # 새 객체, NaN은 맨 뒤
assert sales.sort_values("qty", ascending=False).index.tolist() == [5, 0, 3, 1, 2, 4]  # 내림차순에서도 NaN은 맨 뒤
assert sales.sort_values("qty", na_position="first").index.tolist()[:2] == [2, 4]
rng = np.random.default_rng(0)
many = pd.DataFrame({"k": rng.integers(0, 5, size=300), "i": range(300)})
order = sorted(range(300), key=lambda i: many["k"].iloc[i])
assert many.sort_values("k", kind="stable")["i"].tolist() == order  # 한 열 정렬에서 kind="stable"은 동점의 원래 순서를 지킨다
assert many.sort_values("k", kind="stable", ascending=False)["i"].tolist() == sorted(range(300), key=lambda i: -many["k"].iloc[i])
tie = pd.DataFrame({"k": [2, 1, 2, 1], "n": ["a", "b", "c", "d"]})
assert tie.sort_values("k", kind="stable", ascending=False)["n"].tolist() == ["a", "c", "b", "d"]  # 동점은 원래 순서(NumPy [::-1]와 다르다)
assert tie.sort_values("k", kind="stable")["n"].tolist()[::-1] == ["c", "a", "d", "b"]
vc = sales["item"].value_counts()
assert vc.to_dict() == {"pear": 3, "apple": 2, "kiwi": 1} and vc.index.tolist() == ["pear", "apple", "kiwi"] and vc.index.name == "item"
assert sales["qty"].value_counts().sum() == 4 and sales["qty"].value_counts(dropna=False).sum() == 6  # NaN은 기본으로 뺀다
assert sorted(sales["shop"].value_counts(sort=False).to_dict().items()) == [("A", 3), ("B", 2), ("C", 1)]

d = sales.copy()
d["total"] = d["qty"] * d["price"]
assert d.columns.tolist() == ["shop", "item", "qty", "price", "total"] and d["total"].isna().sum() == 3 and sales.columns.tolist() == ["shop", "item", "qty", "price"]
d["total"] = 1  # 같은 이름의 열이 있으면 바뀐다
assert d["total"].tolist() == [1] * 6 and d.columns.tolist().count("total") == 1
e = sales.assign(total=sales["qty"] * sales["price"])
assert e is not sales and "total" in e.columns and "total" not in sales.columns
d["flag"] = 0
assert d["flag"].tolist() == [0] * 6
try:
    d["bad"] = [1, 2]
    raise SystemExit("길이가 다른 목록은 ValueError여야 한다")
except ValueError:
    pass

a = make()
col = a["qty"]
col.iloc[0] = 99
assert a.loc[0, "qty"] == 12 and col.iloc[0] == 99  # Q5: 꺼낸 열을 고쳐도 원본은 그대로
sub = a[a["qty"] > 0]
sub.loc[0, "qty"] = 7
sl = a.iloc[0:2]
sl.iloc[0, 2] = 3
assert a["qty"].tolist()[:2] == [12, 7] and a.loc[0, "qty"] == 12  # 거른 표·슬라이스도 원본을 못 바꾼다
with warnings.catch_warnings(record=True):  # 체인 대입은 원본을 바꾸지 못한다(경고는 버린다)
    warnings.simplefilter("always")
    a[a["qty"] > 0]["qty"] = 0
    a["qty"][0] = 0
assert a["qty"].tolist()[:2] == [12, 7]
b = a
b.loc[0, "qty"] = 1
assert a.loc[0, "qty"] == 1 and b is a  # 대입은 같은 객체
b2 = a
b2 = b2.fillna(0)
assert b2 is not a and a["qty"].isna().sum() == 2 and a.loc[0, "qty"] == 1  # 새 객체를 다시 붙이면 원본은 그대로
c = a.copy()
c.loc[0, "qty"] = 5
assert a.loc[0, "qty"] == 1
a.loc[a["qty"].isna(), "qty"] = 0
assert a["qty"].tolist() == [1, 7, 0, 9, 0, 15]  # loc 한 번의 대입은 원본을 바꾼다

# 직접 해 보기
sc = pd.DataFrame({"cls": ["x", "y", "x", "z", "y", "x"], "math": [80, None, 90, 70, 85, None], "eng": [75, 88, None, 92, 80, 70]})
assert sc.groupby("cls")["math"].mean().round(1).to_dict() == {"x": 85.0, "y": 85.0, "z": 70.0}
assert sc["math"].isna().sum() == 2 and len(sc.dropna(subset=["math"])) == 4
assert sc.groupby("cls")["eng"].sum().sort_values(ascending=False).index.tolist() == ["y", "x", "z"]
assert sc.assign(total=sc["math"] + sc["eng"])["total"].isna().sum() == 3
print("quiz ok")
