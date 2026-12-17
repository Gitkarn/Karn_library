import numpy as np

scores = np.array([72, 85, 90, 64, 58, 77, 95, 49])

passed = scores >= 70
print(passed.sum())

print(scores[passed])

scores[scores < 60] = 60  # 대입은 원본을 제자리에서 바꾼다
print(scores)

# 도전 1
top = scores[:3]  # 슬라이스는 뷰
top[0] = 0
print(scores[0], np.shares_memory(scores, top))
