votes = ["라", "가", "나", "가", "다", "나", "가", "라"]
club_a = {"민", "수", "영", "호"}
club_b = {"수", "호", "진"}

tally = {}
for v in votes:
    tally[v] = tally.get(v, 0) + 1

for name, count in sorted(tally.items()):
    print(f"{name}: {count}표")

top = max(tally.values())
print("최다 득표:", [name for name, count in sorted(tally.items()) if count == top], top)

print("둘 다:", sorted(club_a & club_b))
print("A에만:", sorted(club_a - club_b))
print("전체:", len(club_a | club_b), "명")

# 도전 1, 2
print("표를 받은 후보", len(set(votes)), "명")
print(tally.get("마"))  # 없는 키는 None
