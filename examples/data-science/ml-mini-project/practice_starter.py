# 미니 프로젝트 직접 해 보기 (뼈대): TODO 부분을 채우세요. 테스트 세트는 건드리지 않습니다.
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def customers(seed, n=300):  # 강의 예시와 같은 합성 표
    r = np.random.default_rng(seed)
    tenure, fee, calls = r.integers(1, 61, n), r.uniform(20, 100, n), r.integers(0, 8, n)
    monthly, autopay = r.integers(0, 2, n), r.integers(0, 2, n)
    z = -1.3 - 0.06 * (tenure - 30) + 0.03 * (fee - 60) + 0.6 * (calls - 3.5) + 1.5 * monthly - 0.8 * autopay
    y = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return np.c_[tenure, fee, calls, monthly, autopay].astype(float), y

X, y = customers(1)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
cands = {"기본": make_pipeline(StandardScaler(), LogisticRegression())}
# TODO 1: 같은 파이프라인에 LogisticRegression(class_weight="balanced")를 쓴 후보 "균형"을 cands에 추가하세요.
# TODO 2: 후보마다 cross_validate(m, Xtr, ytr, cv=5, scoring=["accuracy", "recall"])로 점수를 구해
#         "test_accuracy"와 "test_recall"의 평균을 소수 셋째 자리까지 찍으세요(이름은 test_지만 훈련 세트의 검증 폴드 점수입니다).
# TODO 3: 정확도 평균이 가장 높은 후보와 재현율 평균이 가장 높은 후보를 각각 찍어 같은지 비교하세요.
print(len(ytr), list(cands))
