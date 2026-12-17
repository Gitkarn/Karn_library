# 교차검증 직접 해 보기 (답안)
import warnings

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_score

y = np.r_[np.zeros(16, dtype=int), np.ones(4, dtype=int)]
X = np.arange(20, dtype=float).reshape(-1, 1)
model = DummyClassifier(strategy="most_frequent")

for name, cv in (("KFold(4)", KFold(4)), ("StratifiedKFold(4)", StratifiedKFold(4))):
    pos = [int(y[te].sum()) for _, te in cv.split(X, y)]
    s = cross_val_score(model, X, y, cv=cv)
    print(name, "| 폴드마다 양성 수", pos, "| 정확도", s.round(2).tolist(), "| 평균", round(float(s.mean()), 2), "표준편차", round(float(s.std()), 2))

with warnings.catch_warnings(record=True) as w:  # 양성 수 4가 폴드 수 5보다 작다
    warnings.simplefilter("always")
    folds = list(StratifiedKFold(5).split(X, y))
print("StratifiedKFold(5)의 경고", sorted({type(m.message).__name__ for m in w}), "| 양성이 없는 테스트 폴드 수", sum(int(y[te].sum()) == 0 for _, te in folds))
