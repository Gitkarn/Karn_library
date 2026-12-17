# Series와 DataFrame 만들기, 읽기, 열·행 고르기, 불리언 마스크로 거르기
import pandas as pd

df = pd.DataFrame({  # 열 이름: 열 값 목록(길이가 같아야 한다)
    "item": ["apple", "pear", "kiwi", "plum", "grape"],
    "shop": ["A", "B", "A", "B", "A"],
    "qty": [12, 7, 20, 9, 15],
    "price": [3.5, 4.0, 2.5, 3.0, 6.0],
})
print(df.head(3).to_string())  # 앞 3행. to_string()은 폭에 걸려 잘리지 않게 전부 문자열로 만든다
print(df.shape, {c: df[c].dtype.kind for c in ["qty", "price"]})  # (행 수, 열 수)와 dtype 종류(i 정수, f 실수). dtype 이름은 플랫폼·버전에 기대지 않으려 찍지 않는다
print(df.count().to_dict())  # df.info()가 열마다 보여 주는 비어 있지 않은 값의 수

print(df["qty"].tolist(), df[["item", "qty"]].columns.tolist())  # 열 하나는 Series, 이름 목록은 DataFrame
big = df[df["qty"] >= 10]  # 불리언 마스크로 행 거르기
print(big.to_string())  # 인덱스 레이블 0, 2, 4가 그대로 남는다
print(big.loc[2, "item"], big.iloc[1, 0])  # 레이블 2와 위치 1이 같은 행이다
print(df.loc[1:2, "item"].tolist(), df.iloc[1:2, 0].tolist())  # 앞에서 뒤로 가는 loc은 끝 레이블까지 포함, iloc은 끝 제외

mask = (df["qty"] >= 10) & (df["shop"] == "A")  # 비교마다 괄호를 치고 &로 잇는다
print(df[mask]["item"].tolist(), df[~mask]["item"].tolist())  # ~는 마스크를 뒤집는다

a = pd.Series([1, 2, 3], index=["x", "y", "z"])
b = pd.Series([10, 20, 30], index=["z", "y", "w"])
total = a + b  # 위치가 아니라 레이블이 같은 것끼리 더한다
print(float(total["y"]), float(total["z"]), int(total.isna().sum()))  # 양쪽에 있는 y·z만 계산되고, 한쪽에만 있는 x와 w는 NaN
