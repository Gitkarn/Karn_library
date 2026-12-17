# 평가지표와 데이터 누수: 혼동행렬에서 네 지표를 계산하고, 임계값 변화와 데이터 누수 세 가지를 확인한다
import numpy as np
from sklearn.metrics import confusion_matrix

def counts(y, pred):  # 혼동행렬의 네 칸 (TP, FP, FN, TN). 양성은 1
    return (int(((pred == 1) & (y == 1)).sum()), int(((pred == 1) & (y == 0)).sum()),
            int(((pred == 0) & (y == 1)).sum()), int(((pred == 0) & (y == 0)).sum()))

def ratio(a, b):  # a / b. b가 0이면 정의되지 않으므로 None
    return None if b == 0 else round(a / b, 3)

def metrics(y, pred):
    tp, fp, fn, tn = counts(y, pred)
    return {"정확도": ratio(tp + tn, tp + fp + fn + tn), "정밀도": ratio(tp, tp + fp),
            "재현율": ratio(tp, tp + fn), "F1": ratio(2 * tp, 2 * tp + fp + fn)}  # F1 = 2TP / (2TP + FP + FN)

y = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
pred = np.array([1, 1, 0, 0, 1, 0, 0, 0, 0, 0])
print("TP, FP, FN, TN =", counts(y, pred), metrics(y, pred))
tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()  # scikit-learn은 [[TN, FP], [FN, TP]] 순서
print("scikit-learn 혼동행렬과 같은 칸", (int(tp), int(fp), int(fn), int(tn)) == counts(y, pred))

y_rare = np.r_[np.zeros(95, dtype=int), np.ones(5, dtype=int)]  # 양성 5%
print("늘 0을 내는 예측기", metrics(y_rare, np.zeros(100, dtype=int)))  # 정밀도는 TP + FP = 0이라 None

labels = np.array([1, 1, 0, 1, 0, 1, 0, 0, 0, 0])
score = np.array([0.95, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1])  # 점수가 높은 순
for t in (0.85, 0.75, 0.65, 0.45):  # 점수 >= 임계값이면 양성으로 예측
    m = metrics(labels, (score >= t).astype(int))
    print("임계값", t, "정밀도", m["정밀도"], "재현율", m["재현율"])

x = np.array([2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 30.0])  # 앞 여섯이 훈련, 뒤 둘이 테스트
tr, te = np.arange(6), np.arange(6, 8)
m_all, s_all = x.mean(), x.std()  # 잘못된 순서: 분리 전에 전체로 표준화
m_tr, s_tr = x[tr].mean(), x[tr].std()  # 올바른 순서: 훈련의 평균과 표준편차만 쓴다
print("테스트 값 30의 z-점수: 훈련 통계", round((30.0 - m_tr) / s_tr, 1), "전체 통계", round((30.0 - m_all) / s_all, 1))
print("훈련 특성의 평균: 전체 통계로 바꾸면", round(float(((x[tr] - m_all) / s_all).mean()), 1), "| 훈련 통계로 바꾸면 0", bool(abs(((x[tr] - m_tr) / s_tr).mean()) < 1e-12))

rows = np.array([[1, 2], [3, 1], [2, 2], [0, 3], [3, 3], [1, 0], [2, 1], [0, 0]])  # 서로 다른 행 8개
X, yy = np.vstack([rows, rows]), np.r_[[1, 0, 0, 1, 1, 0, 1, 0], [1, 0, 0, 1, 1, 0, 1, 0]]  # 행마다 복사본이 하나씩
def lookup_accuracy(train, test):  # 같은 행이 훈련에 있으면 그 레이블, 없으면 훈련 다수결을 낸다
    table = {tuple(r): l for r, l in zip(X[train].tolist(), yy[train].tolist())}
    major = int(yy[train].mean() >= 0.5)
    return float(np.mean([table.get(tuple(r), major) == l for r, l in zip(X[test].tolist(), yy[test].tolist())]))
for name, test in (("복사본이 훈련에 있는 분리", np.arange(4)), ("복사본까지 테스트로 보낸 분리", np.r_[0:4, 8:12])):
    train = np.setdiff1d(np.arange(16), test)
    shared = len({tuple(r) for r in X[train].tolist()} & {tuple(r) for r in X[test].tolist()})
    print(name, "| 훈련과 겹치는 행", shared, "| 외우는 모델의 테스트 정확도", lookup_accuracy(train, test))

def selection_accuracy(seed, leaky):  # 잡음 특성 200개와 무작위 레이블 20개: 중심화한 교차곱 합(표본 공분산에 비례)의 절댓값이 가장 큰 특성 하나로 뒤 10개를 맞힌다. 열별 표준편차를 나누지 않아 Pearson 상관 순위와 다를 수 있다
    rng = np.random.default_rng(seed)
    Xr, yr = rng.standard_normal((20, 200)), rng.integers(0, 2, 20)
    idx = np.arange(20) if leaky else np.arange(10)  # 누수: 테스트 행까지 보고 특성을 고른다
    c = ((Xr[idx] - Xr[idx].mean(0)) * (yr[idx] - yr[idx].mean())[:, None]).sum(0)
    j = int(np.abs(c).argmax())
    return float(((np.sign(c[j]) * Xr[10:, j] > 0).astype(int) == yr[10:]).mean())
leaky = np.mean([selection_accuracy(s, True) for s in range(200)])
honest = np.mean([selection_accuracy(s, False) for s in range(200)])
print("시드 200개 평균: 테스트까지 보고 고르면 0.7 초과", bool(leaky > 0.7), "| 훈련만 보고 고르면 0.5와 0.1 안", bool(abs(honest - 0.5) < 0.1))
