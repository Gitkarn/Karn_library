# 교차검증 직접 해 보기 (뼈대): TODO 부분을 채우세요.
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_score

y = np.r_[np.zeros(16, dtype=int), np.ones(4, dtype=int)]  # 양성 4개가 끝에 몰린 20행
X = np.arange(20, dtype=float).reshape(-1, 1)  # 늘 다수 클래스를 내는 예측기는 X를 보지 않는다
model = DummyClassifier(strategy="most_frequent")

# TODO 1: KFold(4)와 StratifiedKFold(4)에서 폴드마다 테스트 행의 양성 수를 리스트로 찍으세요.
# TODO 2: 각 분할기로 cross_val_score(model, X, y, cv=...)를 구해 점수 리스트를 찍으세요(기본 점수는 정확도입니다).
# TODO 3: 두 경우의 점수 평균과 표준편차(np.std)를 소수 둘째 자리까지 찍으세요.
# 도전: StratifiedKFold(5)로 바꾸면 양성 수(4)가 폴드 수보다 작습니다. warnings.catch_warnings(record=True)로 경고의 종류를 확인하세요.
print(int(y.sum()), X.shape, model.strategy)
