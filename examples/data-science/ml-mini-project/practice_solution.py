# 미니 프로젝트 직접 해 보기 (답안): 테스트 세트는 건드리지 않고 훈련 세트의 교차검증만 쓴다
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def customers(seed, n=300):
    r = np.random.default_rng(seed)
    tenure, fee, calls = r.integers(1, 61, n), r.uniform(20, 100, n), r.integers(0, 8, n)
    monthly, autopay = r.integers(0, 2, n), r.integers(0, 2, n)
    z = -1.3 - 0.06 * (tenure - 30) + 0.03 * (fee - 60) + 0.6 * (calls - 3.5) + 1.5 * monthly - 0.8 * autopay
    y = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return np.c_[tenure, fee, calls, monthly, autopay].astype(float), y

X, y = customers(1)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
cands = {"기본": make_pipeline(StandardScaler(), LogisticRegression()),
         "균형": make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced"))}
acc, rec = {}, {}
for k, m in cands.items():
    cv = cross_validate(m, Xtr, ytr, cv=5, scoring=["accuracy", "recall"])
    acc[k], rec[k] = float(cv["test_accuracy"].mean()), float(cv["test_recall"].mean())
    print(k, "| 정확도", round(acc[k], 3), "재현율", round(rec[k], 3))
print("정확도로 고른 후보", max(acc, key=acc.get), "| 재현율로 고른 후보", max(rec, key=rec.get))
