weight_kg = 3.5
base_won = 3000
per_kg_won = 500

fare = base_won + weight_kg * per_kg_won
print(f"요금: {fare:,.0f}원")

total = fare * 10
print(f"10건 합계: {total:,.0f}원")

# 도전: 무게를 두 배로 바꾸면 요금은 두 배가 되는가?
weight_kg = weight_kg * 2
print(f"7kg 요금: {base_won + weight_kg * per_kg_won:,.0f}원")
