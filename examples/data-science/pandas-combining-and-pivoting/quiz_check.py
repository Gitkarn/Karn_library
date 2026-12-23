import numpy as np
import pandas as pd

# Q1: 둘째 행이 첫째 행의 두 배라 행렬식은 0이다.
matrix = np.array([[1, 2], [2, 4]])
assert np.linalg.det(matrix) == 0

# Q2: 인덱스를 새로 붙여도 같은 주문 ID가 남는다.
batch = pd.DataFrame({"order_id": ["O1"]})
repeated = pd.concat([batch, batch], ignore_index=True)
assert repeated.index.tolist() == [0, 1]
assert repeated["order_id"].tolist() == ["O1", "O1"]

# Q3: 고객이 없는 주문은 inner에서만 빠진다.
orders = pd.DataFrame({"customer_id": ["C1", "C1", "C9"], "amount": [20, 30, 10]})
customers = pd.DataFrame({"customer_id": ["C1"], "region": ["North"]})
inner = orders.merge(customers, on="customer_id", how="inner", validate="many_to_one")
left = orders.merge(customers, on="customer_id", how="left",
                    validate="many_to_one", indicator=True)
assert (len(inner), inner["amount"].sum()) == (2, 50)
assert (len(left), left["amount"].sum()) == (3, 60)
assert left.loc[left["_merge"] == "left_only", "amount"].tolist() == [10]

# Q4: 고객 쪽 키가 두 번 나오면 C1의 주문 각각이 두 번 매칭된다.
duplicates = pd.concat([customers, customers], ignore_index=True)
inflated = orders.merge(duplicates, on="customer_id", how="left")
assert (len(inflated), inflated["amount"].sum()) == (5, 110)
try:
    orders.merge(duplicates, on="customer_id", how="left", validate="many_to_one")
except pd.errors.MergeError:
    pass
else:
    raise AssertionError("중복 고객 키를 허용했습니다.")

# Q5: 같은 칸의 두 주문을 더하고, 실제 0과 관측이 없는 칸을 구별한다.
sales = pd.DataFrame({
    "region": ["North", "North", "North", "South"],
    "channel": ["web", "web", "store", "store"], "amount": [20, 30, 40, 0],
})
summary = sales.pivot_table(index="region", columns="channel", values="amount", aggfunc="sum")
assert summary.loc["North", "web"] == 50
assert summary.loc["South", "store"] == 0
assert pd.isna(summary.loc["South", "web"])
assert summary.fillna(0).loc["South", "web"] == 0

print("quiz checks passed")
