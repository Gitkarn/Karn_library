# ML 미니 프로젝트: 합성 고객 표로 분할 → 기준선 → 교차검증 비교 → 테스트 한 번 → 점검표를 따라간다
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

def customers(seed, n=300):  # 합성 표: 이탈(1)은 아래 식으로 정한 확률로 뽑는다(진짜 고객 데이터가 아니다)
    r = np.random.default_rng(seed)
    tenure, fee, calls = r.integers(1, 61, n), r.uniform(20, 100, n), r.integers(0, 8, n)
    monthly, autopay = r.integers(0, 2, n), r.integers(0, 2, n)  # 0/1로 인코딩한 범주
    z = -1.3 - 0.06 * (tenure - 30) + 0.03 * (fee - 60) + 0.6 * (calls - 3.5) + 1.5 * monthly - 0.8 * autopay
    y = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return np.c_[tenure, fee, calls, monthly, autopay].astype(float), y

X, y = customers(1)  # 1) 문제 정의: 특성 5개로 이탈(1) 여부를 예측, 선택 지표는 정확도(기준선과 비교), 재현율은 함께 보고
print("행", X.shape[0], "| 이탈 비율", round(float(y.mean()), 2))
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)  # 2) 무엇보다 먼저 분할
print("훈련", len(ytr), "테스트", len(yte), "| 테스트 1행은", round(1 / len(yte), 3))

models = {"기준선": DummyClassifier(strategy="most_frequent"),  # 3) 늘 다수 클래스를 내는 기준선
          "로지스틱": make_pipeline(StandardScaler(), LogisticRegression()),  # 4) 표준화는 폴드 안에서
          "트리": DecisionTreeClassifier(max_depth=3, random_state=0),
          "포레스트": RandomForestClassifier(n_estimators=30, max_depth=4, random_state=0, n_jobs=1)}
cv = {k: cross_val_score(m, Xtr, ytr, cv=5) for k, m in models.items()}  # 훈련 세트만, 기본 점수는 정확도
for k, s in cv.items():
    print(k, "| 교차검증 정확도 평균", round(float(s.mean()), 3), "표준편차", round(float(s.std()), 3))

best = max((k for k in cv if k != "기준선"), key=lambda k: cv[k].mean())  # 5) 선택은 교차검증 평균(정확도)으로
print("선택:", best, "| 기준선보다 높음:", bool(cv[best].mean() > cv["기준선"].mean()))
final = models[best].fit(Xtr, ytr)  # 훈련 세트 전체로 다시 맞춘다
print("훈련 정확도", round(float(final.score(Xtr, ytr)), 3), "(교차검증 평균과 비교)")
pred = final.predict(Xte)  # 선택 뒤 테스트는 최종 평가에만 쓰고 결과로 다시 고르지 않는다
print("테스트 정확도", round(float((pred == yte).mean()), 3), "재현율", round(float(pred[yte == 1].mean()), 3))
print("참고: 기준선의 테스트 정확도", round(float(models["기준선"].fit(Xtr, ytr).score(Xte, yte)), 3))  # 6) 비교 기준, 선택에는 쓰지 않는다
