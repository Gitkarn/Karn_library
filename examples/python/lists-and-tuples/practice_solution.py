scores = [72, 95, 88, 61, 95, 79]

ranked = sorted(scores, reverse=True)  # scores 자체는 그대로다
print("상위 3개:", ranked[:3])

passed = [s for s in scores if s >= 70]
print(f"70점 이상 {len(passed)}명:", passed)

low, high = min(scores), max(scores)  # 오른쪽은 튜플이고 왼쪽 이름 둘이 풀어 받는다
print(f"최저 {low}, 최고 {high}")

backup = scores  # 별칭: 같은 리스트
snapshot = scores.copy()  # 얕은 복사: 새 리스트
scores.append(100)
print(len(scores), len(backup), len(snapshot))

# 도전 1
print(f"합격자 평균 {sum(passed) / len(passed):.1f}")

# 도전 2: remove는 처음 나오는 95 하나만 지우므로 95가 하나 남는다
scores.remove(95)
print(scores)
