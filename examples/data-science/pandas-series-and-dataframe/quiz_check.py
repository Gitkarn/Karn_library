# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
import io

import numpy as np
import pandas as pd

a = np.array([1, 2, 3, 4])
assert a[(a > 1) & (a < 4)].tolist() == [2, 3]  # Q1: NumPy 2강 복습
for bad in (lambda: a[(a > 1) and (a < 4)], lambda: a[a > 1 & a < 4]):
    try:
        bad()
        raise SystemExit("괄호 없는 &나 and는 오류여야 한다")
    except ValueError:
        pass

df = pd.DataFrame({
    "item": ["apple", "pear", "kiwi", "plum", "grape"],
    "shop": ["A", "B", "A", "B", "A"],
    "qty": [12, 7, 20, 9, 15],
    "price": [3.5, 4.0, 2.5, 3.0, 6.0],
})
# 이론 1: Series, DataFrame, 인덱스
assert df.shape == (5, 4) and len(df) == 5 and df.columns.tolist() == ["item", "shop", "qty", "price"]
assert df.index.tolist() == [0, 1, 2, 3, 4] and isinstance(df.index, pd.RangeIndex)  # 기본 인덱스는 0부터의 레이블
assert df["qty"].dtype.kind == "i" and df["price"].dtype == np.float64 and df["qty"].dtype != df["price"].dtype  # 열마다 dtype
assert pd.DataFrame({"a": ["x", 1]})["a"].dtype == object  # 문자열과 숫자가 섞이면 문자열 dtype이 아니다
uniq = pd.DataFrame({"a": [1, 2], "b": [3, 4]}, index=["a", "x"])
assert isinstance(uniq["a"], pd.Series) and isinstance(uniq.loc["a"], pd.Series)  # 이름과 레이블이 겹쳐도 각각 Series
assert isinstance(pd.DataFrame([[1, 2], [3, 4]], columns=["a", "a"])["a"], pd.DataFrame)  # 열 이름이 겹치면 DataFrame
assert isinstance(pd.DataFrame({"qty": [1, 2]}, index=[1, 1]).loc[1], pd.DataFrame)  # 행 레이블이 겹쳐도 DataFrame
wide = pd.DataFrame([[0] * 101], columns=[f"c{i}" for i in range(101)])
wbuf, nbuf = io.StringIO(), io.StringIO()
assert wide.info(buf=wbuf) is None and "non-null" not in wbuf.getvalue()  # 열이 101개면 열별 출력을 생략한다
wide.iloc[:, :100].info(buf=nbuf)
assert "non-null" in nbuf.getvalue()  # 100열까지는 열별로 찍는다
small = df.head(3)
obuf, sbuf = io.StringIO(), io.StringIO()
with pd.option_context("display.max_info_rows", 2):  # 행 한도를 작게 바꿔 재현하고 옵션은 자동 복원된다
    assert small.info(buf=obuf) is None and "non-null" not in obuf.getvalue() and "int64" in obuf.getvalue()  # 행이 많으면 개수만 생략
    assert small.info(buf=sbuf, show_counts=True) is None and "non-null" in sbuf.getvalue()  # show_counts=True로 강제 표시
assert pd.get_option("display.max_info_rows") == 1690785  # 복원 확인
assert isinstance(df["qty"].to_numpy(), np.ndarray) and df["qty"].to_numpy().tolist() == [12, 7, 20, 9, 15]
assert df.head().shape == df.head(10).shape == (5, 4) and df.head(3).shape == (3, 4)  # 기본 5행, 모자라면 있는 만큼
assert pd.Series([5, 6, 7], index=["a", "b", "c"]).loc["b"] == 6
try:
    pd.DataFrame({"a": [1, 2], "b": [1, 2, 3]})
    raise SystemExit("열 길이가 다르면 ValueError여야 한다")
except ValueError:
    pass
buf = io.StringIO()
assert df.info(buf=buf, memory_usage=False) is None and "RangeIndex: 5 entries" in buf.getvalue()  # info는 None
assert df.count().to_dict() == {"item": 5, "shop": 5, "qty": 5, "price": 5} and "5 non-null" in buf.getvalue()  # info가 보여 주는 개수
s1 = pd.Series([1, 2, 3], index=["x", "y", "z"])
s2 = pd.Series([10, 20, 30], index=["z", "y", "w"])
tot = s1 + s2
assert tot["y"] == 22 and tot["z"] == 13 and tot.isna().sum() == 2 and set(tot.index) == {"x", "y", "z", "w"}  # 레이블로 짝짓기
assert [float(tot["y"]), float(tot["z"])] == [22.0, 13.0] and tot[["x", "w"]].isna().all()  # 양쪽에 있는 y·z만 계산
assert (s1 + pd.Series([10, 20, 30], index=["x", "y", "z"])).tolist() == [11, 22, 33]  # 인덱스가 같으면 순서대로
assert (s1 + pd.Series([30, 20, 10], index=["z", "y", "x"])).to_dict() == {"x": 11, "y": 22, "z": 33}  # 순서가 달라도 레이블로 짝

# 이론 2: 열 고르기, loc, iloc
assert isinstance(df["qty"], pd.Series) and isinstance(df[["qty"]], pd.DataFrame) and df[["item", "qty"]].shape == (5, 2)  # Q4
try:
    df["item", "qty"]
    raise SystemExit("튜플은 KeyError여야 한다")
except KeyError:
    pass
assert df.loc[2:1].shape == (0, 4) and df.loc[1:2].index.tolist() == [1, 2] and df.iloc[1:2].index.tolist() == [1]  # 뒤에서 앞으로 가는 loc 슬라이스는 두 레이블이 있어도 빈 표
assert len(df.loc[1:2]) == 2 and len(df.iloc[1:2]) == 1 and len(df.loc[1:3]) == 3 and len(df.iloc[1:3]) == 2  # Q2
assert df.loc[1:2].index.tolist() == [1, 2] and df.iloc[1:3].index.tolist() == [1, 2]
assert df.loc[1:2, "item":"qty"].columns.tolist() == ["item", "shop", "qty"]  # 열 슬라이스도 끝 포함
assert df.iloc[1:3, 0:2].columns.tolist() == ["item", "shop"]
big = df[df["qty"] >= 10]
assert big.index.tolist() == [0, 2, 4] and big.loc[2, "item"] == "kiwi" and big.iloc[2]["item"] == "grape" and big.iloc[2, 0] == "grape"  # Q3
for bad, err in ((lambda: big.loc[1], KeyError), (lambda: big.iloc[3], IndexError)):
    try:
        bad()
        raise SystemExit("없는 레이블은 KeyError, 범위 밖 위치는 IndexError여야 한다")
    except err:
        pass
assert df.loc[1:9].index.tolist() == [1, 2, 3, 4]  # 기본(정렬된) 인덱스에서는 범위 밖 끝 레이블도 오류가 아니다
assert isinstance(df.loc[1], pd.Series) and isinstance(df.loc[[1]], pd.DataFrame) and df.loc[[1]].shape == (1, 4)
numbered = pd.DataFrame({"v": [10, 20, 30, 40, 50]}, index=[2, 1, 0, 4, 3])
assert numbered[0:2].index.tolist() == [2, 1] == numbered.iloc[0:2].index.tolist()  # []의 정수 슬라이스는 위치로 자른다
assert numbered["v"][0:2].tolist() == [10, 20] == numbered["v"].iloc[0:2].tolist() and numbered["v"].loc[0:2].tolist() == []  # Series도 같다
assert numbered.loc[1:4].index.tolist() == [1, 0, 4]  # loc은 레이블 1의 위치부터 4의 위치까지 끝 포함
assert numbered.loc[0:2].shape == (0, 1)  # 끝 레이블이 시작보다 앞에 있으면 빈 결과
try:
    numbered.loc[1:9]
    raise SystemExit("순서가 섞인 인덱스에서 없는 끝 레이블은 KeyError여야 한다")
except KeyError:
    pass
assert pd.DataFrame({"v": [1, 2, 3, 4]}, index=[1, 2, 4, 5]).loc[2:3].index.tolist() == [2]  # 정렬된 인덱스는 없는 끝 레이블도 허용(끝 행은 없어서 빠짐)
assert numbered["v"].loc[0] == 30 and numbered["v"].iloc[0] == 10 and numbered["v"][0] == 30  # 정수 레이블이면 []도 레이블
try:
    pd.Series([1, 2], index=["a", "b"])[0]
    raise SystemExit("문자열 인덱스에서 s[0]은 고정 버전에서 KeyError여야 한다")
except KeyError:
    pass

# 이론 3: 불리언 마스크
m = df["qty"] >= 10
assert m.dtype == bool and m.index.equals(df.index) and df[m].index.tolist() == [0, 2, 4] and (~m).tolist() == [False, True, False, True, False]
both = (df["qty"] >= 10) & (df["shop"] == "A")
either = (df["shop"] == "B") | (df["qty"] >= 15)
assert df[both]["item"].tolist() == ["apple", "kiwi", "grape"] and df[either]["item"].tolist() == ["pear", "kiwi", "plum", "grape"]
assert df[~both]["item"].tolist() == ["pear", "plum"] and df[df["shop"].isin(["B"])]["item"].tolist() == ["pear", "plum"]
none = df[df["qty"] > 100]
assert none.shape == (0, 4) and none.columns.tolist() == df.columns.tolist()  # 참이 없으면 빈 표(열은 유지)
for bad in (lambda: df[(df["qty"] >= 10) and (df["shop"] == "A")], lambda: not (df["qty"] >= 10), lambda: bool(pd.Series([True])), lambda: bool(pd.Series([], dtype=bool))):
    try:
        bad()
        raise SystemExit("and, not은 ValueError여야 한다")
    except ValueError:
        pass  # Q5
try:
    df["qty"] >= 10 & df["shop"] == "A"
    raise SystemExit("괄호 없는 식은 이 데이터에서 TypeError여야 한다")
except TypeError:
    pass
s = pd.Series([12, 7, 20, 9, 15])
assert (s > 10 & 20).tolist() == [True] * 5 == (s > 0).tolist() and (10 & 20) == 0  # 오류 없이 틀리는 경우: s > (10 & 20)
assert ((s > 10) & (s < 20)).tolist() == [True, False, False, False, True]

# 직접 해 보기
days = ["mon", "tue", "wed", "thu", "fri", "sat"]
w = pd.DataFrame({"temp": [18, 21, 25, 19, 23, 27], "rain": [5, 0, 0, 12, 0, 0]}, index=days)
assert w[w["temp"] >= 22].index.tolist() == ["wed", "fri", "sat"] and len(w[(w["rain"] == 0) & (w["temp"] >= 20)]) == 4
assert w.loc["tue":"thu", "temp"].tolist() == w.iloc[1:4, 0].tolist() == [21, 25, 19] and w[w["temp"] >= 40].shape == (0, 2)
print("quiz ok")
