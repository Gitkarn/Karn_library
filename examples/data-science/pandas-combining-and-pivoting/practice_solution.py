import pandas as pd

morning = pd.DataFrame({
    "session": ["am", "am"], "member_id": ["M1", "M2"], "minutes": [20, 25],
})
afternoon = pd.DataFrame({
    "session": ["pm", "pm", "pm"], "member_id": ["M1", "M1", "M3"],
    "minutes": [30, 50, 15],
})
members = pd.DataFrame({"member_id": ["M1", "M2"], "team": ["A", "B"]})

attendance = pd.concat([morning, afternoon], ignore_index=True)
print("attendance:", len(attendance), attendance["minutes"].sum())

joined = attendance.merge(members, on="member_id", how="left",
                          validate="many_to_one", indicator=True)
unmatched = joined.loc[joined["_merge"] == "left_only", "member_id"]
print("unmatched:", unmatched.tolist())

report = joined.assign(team=joined["team"].fillna("Unknown"))
summary = report.pivot_table(index="team", columns="session",
                             values="minutes", aggfunc="mean")
print(summary.to_string(index_names=False))
