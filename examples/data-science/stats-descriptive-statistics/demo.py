# 기술통계: 중심(평균·중앙값·최빈값), 퍼짐(범위·ddof), 사분위수, 이상치, z-점수
import statistics

import numpy as np

scores = np.array([60, 70, 70, 80, 90, 100])  # 시험 점수 6개(코드 안의 숫자)
values, counts = np.unique(scores, return_counts=True)  # NumPy에는 최빈값 함수가 없다
print(f"평균 {scores.mean():.2f}, 중앙값 {np.median(scores)}, 최빈값 {values[counts == counts.max()]}")
print(f"범위 {scores.max() - scores.min()}")

print(f"분산 ddof=0 {scores.var():.2f}, ddof=1 {scores.var(ddof=1):.2f}")  # NumPy 기본은 ddof=0
data = scores.tolist()
print(bool(np.isclose(scores.std(), statistics.pstdev(data))), bool(np.isclose(scores.std(ddof=1), statistics.stdev(data))))

q1, q3 = np.percentile(scores, [25, 75])  # 기본 method="linear": 데이터 사이를 직선으로 잇는다
print(f"Q1 {q1}, Q3 {q3}, IQR {q3 - q1}")
print(np.percentile(scores, [25, 75], method="lower"))  # 방법을 바꾸면 값이 달라진다

wild = scores.copy()
wild[-1] = 1000  # 가장 큰 값 하나를 훨씬 크게
print(f"이상치 뒤 평균 {wild.mean():.2f}, 중앙값 {np.median(wild)}")

z = (scores - scores.mean()) / scores.std()  # 점수 전체를 모집단으로 보고 ddof=0으로 표준화
print(np.round(z, 2))
print(bool(np.isclose(z.mean(), 0)), bool(np.isclose(z.std(), 1)))
