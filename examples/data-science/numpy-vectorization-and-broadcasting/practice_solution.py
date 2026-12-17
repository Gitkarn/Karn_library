import numpy as np

np.set_printoptions(precision=3, suppress=True)  # 보이는 자릿수만 고정한다

scores = np.array([[80, 90, 70], [60, 75, 80], [100, 90, 90]])
weights = np.array([0.5, 0.3, 0.2])

student_mean = scores.mean(axis=1)
subject_mean = scores.mean(axis=0)
print(student_mean, subject_mean)

print(scores - subject_mean)  # (3, 3) - (3,): 열마다 같은 평균을 뺀다

print((scores * weights).sum(axis=1))  # (3, 3) * (3,): 열(과목)마다 가중치를 곱한 뒤 행별 합

# 도전 1
wrong = scores - student_mean  # (3,)이 (1, 3)으로 보여 j번 평균이 j번 열에서 빠진다(오류는 없다)
right = scores - scores.mean(axis=1, keepdims=True)  # (3, 1)로 행 방향
print(np.array_equal(wrong, right))
print(right)
