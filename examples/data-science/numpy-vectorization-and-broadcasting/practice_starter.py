# 성적표 계산 (뼈대): TODO 부분을 채우세요.
import numpy as np

np.set_printoptions(precision=3, suppress=True)  # 보이는 자릿수만 고정한다

# 행은 학생 3명, 열은 과목 3개
scores = np.array([[80, 90, 70], [60, 75, 80], [100, 90, 90]])
weights = np.array([0.5, 0.3, 0.2])  # 과목별 가중치

# TODO 1: 학생별 평균(axis=1)과 과목별 평균(axis=0)을 출력하세요.
# TODO 2: 과목별 평균을 뺀 편차 scores - subject_mean을 출력하세요.
# TODO 3: scores * weights를 학생별로 합해(axis=1) 가중 총점을 출력하세요.
# 도전 1: scores - student_mean은 3x3이라 오류 없이 계산되지만 틀린 값입니다.
#         keepdims=True로 만든 올바른 편차와 np.array_equal로 비교해 출력하세요.
print(scores.shape, weights.shape)
