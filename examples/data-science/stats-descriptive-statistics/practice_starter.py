# 기술통계 직접 해 보기 (뼈대): TODO 부분을 채우세요.
import numpy as np

scores = np.array([52, 61, 61, 68, 74, 79, 88, 93])  # 학생 8명의 점수

# TODO 1: 평균, 중앙값, 최빈값(np.unique의 return_counts 사용)을 출력하세요.
# TODO 2: 표본 표준편차(ddof=1)와 Q1·Q3·IQR(기본 linear)을 출력하세요.
# TODO 3: 마지막 점수 93을 930으로 바꾼 복사본의 평균과 중앙값을 출력하세요. 원본은 바꾸지 않습니다.
# 도전: 원본 점수를 ddof=1로 표준화한 z-점수를 소수 둘째 자리까지 출력하고, np.std(z, ddof=1)이 1에 가까운지 확인하세요.
print(scores.size)
