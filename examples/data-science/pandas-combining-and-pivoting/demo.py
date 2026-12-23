import pandas as pd

day1 = pd.DataFrame({
    "order_id": ["O1", "O2"], "customer_id": ["C1", "C2"],
    "channel": ["web", "store"], "amount": [20, 0],
})
day2 = pd.DataFrame({
    "order_id": ["O3", "O4", "O5"], "customer_id": ["C1", "C3", "C9"],
    "channel": ["web", "store", "web"], "amount": [30, 40, 10],
})
customers = pd.DataFrame({
    "customer_id": ["C1", "C2", "C3", "C4"],
    "region": ["North", "South", "North", "South"],
})
orders = pd.concat([day1, day2], ignore_index=True)
inner = orders.merge(customers, on="customer_id", how="inner", validate="many_to_one")
left = orders.merge(customers, on="customer_id", how="left",
                    validate="many_to_one", indicator=True)
print("orders:", len(orders), orders["amount"].sum())
print("inner:", len(inner), inner["amount"].sum())
print("left:", len(left), left["amount"].sum())
print("unmatched:", left.loc[left["_merge"] == "left_only", "order_id"].tolist())

# 고객을 찾지 못한 주문도 보고서에 남긴다.
report = left.assign(region=left["region"].fillna("Unknown"))
summary = report.pivot_table(index="region", columns="channel",
                             values="amount", aggfunc="sum")
print(summary.to_string(index_names=False))
