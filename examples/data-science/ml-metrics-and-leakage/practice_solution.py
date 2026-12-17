import numpy as np

y = np.array([1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0])
score = np.array([0.9, 0.2, 0.6, 0.7, 0.3, 0.4, 0.1, 0.55, 0.2, 0.1, 0.8, 0.35])

def ratio(a, b):
    return None if b == 0 else round(a / b, 3)

def counts(pred):
    return (int(((pred == 1) & (y == 1)).sum()), int(((pred == 1) & (y == 0)).sum()),
            int(((pred == 0) & (y == 1)).sum()), int(((pred == 0) & (y == 0)).sum()))

tp, fp, fn, tn = counts((score >= 0.5).astype(int))
print("TP, FP, FN, TN =", tp, fp, fn, tn)
print("정확도", ratio(tp + tn, 12), "정밀도", ratio(tp, tp + fp), "재현율", ratio(tp, tp + fn), "F1", ratio(2 * tp, 2 * tp + fp + fn))

recalls = [ratio(counts((score >= t).astype(int))[0], int(y.sum())) for t in (0.25, 0.5, 0.75)]
print("재현율", recalls, "임계값이 커질 때 늘지 않음", all(a >= b for a, b in zip(recalls, recalls[1:])))

tp0, fp0, fn0, tn0 = counts(np.zeros(12, dtype=int))
print("늘 0을 내는 예측기 정확도", ratio(tp0 + tn0, 12), "정밀도", ratio(tp0, tp0 + fp0))

for t in (0.85, 0.95):  # 도전
    tpc, fpc, _, _ = counts((score >= t).astype(int))
    print("임계값", t, "정밀도", ratio(tpc, tpc + fpc), "재현율", ratio(tpc, int(y.sum())))
