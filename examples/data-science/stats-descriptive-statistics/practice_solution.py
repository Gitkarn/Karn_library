import numpy as np

scores = np.array([52, 61, 61, 68, 74, 79, 88, 93])

values, counts = np.unique(scores, return_counts=True)
print(f"평균 {scores.mean():.2f}, 중앙값 {np.median(scores)}, 최빈값 {values[counts == counts.max()]}")

q1, q3 = np.percentile(scores, [25, 75])  # 기본 method="linear"
print(f"표본 표준편차 {scores.std(ddof=1):.2f}, Q1 {q1}, Q3 {q3}, IQR {q3 - q1}")

wild = scores.copy()  # 복사본만 바꾼다
wild[-1] = 930
print(f"평균 {wild.mean():.2f}, 중앙값 {np.median(wild)}")

z = (scores - scores.mean()) / scores.std(ddof=1)  # 표본 추정값(ddof=1)으로 표준화
print(np.round(z, 2), bool(np.isclose(np.std(z, ddof=1), 1)))
