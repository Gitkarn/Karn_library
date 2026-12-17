# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 각 문장은 아래의 데이터·시드·설정에서 확인한 관측이고 일반 정리로 쓰지 않는다. 합성 표는 로그 오즈가 특성의 선형식이라 로지스틱에 유리하게 만든 것이다.
# 경계 반례(기준선 정확도, 작은 테스트 세트의 변동, 데이터 시드별 순위 변동, 교차검증 선택이 테스트 최고가 아닌 경우, 지표에 따라 바뀌는 선택, 분할 전 표준화)를 함께 확인한다.
# 난수는 default_rng 시드, 트리·포레스트·분할에는 random_state, n_jobs=1. 교차검증 점수는 반올림·부등식·범위로 단언하고 부동소수 비교는 rtol=0과 atol로 한다.
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold, StratifiedKFold, check_cv, cross_val_score, cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

def customers(seed, n=300):
    r = np.random.default_rng(seed)
    tenure, fee, calls = r.integers(1, 61, n), r.uniform(20, 100, n), r.integers(0, 8, n)
    monthly, autopay = r.integers(0, 2, n), r.integers(0, 2, n)
    z = -1.3 - 0.06 * (tenure - 30) + 0.03 * (fee - 60) + 0.6 * (calls - 3.5) + 1.5 * monthly - 0.8 * autopay
    y = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return np.c_[tenure, fee, calls, monthly, autopay].astype(float), y

def logit(**kw):
    return make_pipeline(StandardScaler(), LogisticRegression(**kw))

def tree(rs=0):
    return DecisionTreeClassifier(max_depth=3, random_state=rs)

def forest(rs=0):
    return RandomForestClassifier(n_estimators=30, max_depth=4, random_state=rs, n_jobs=1)

def split(X, y, rs=0):
    return train_test_split(X, y, test_size=0.25, stratify=y, random_state=rs)

X, y = customers(1)
Xtr, Xte, ytr, yte = split(X, y)

# 24강 복습(Q1): 이 표의 이진 분류기에서 cross_val_score 기본은 섞지 않는 층화 5겹이고 점수는 모델의 score(여기서는 정확도).
# 경계: 다중 레이블 타깃이면 분류기여도 KFold이고, score가 정확도가 아닌 추정기에서는 기본 점수와 scoring="accuracy"가 다르다
assert isinstance(check_cv(5, np.c_[[0, 1] * 5, [0, 0, 1, 1, 0, 0, 1, 1, 0, 1]], classifier=True), KFold)

class Recall(ClassifierMixin, BaseEstimator):  # score가 재현율인 추정기(입력과 무관하게 늘 1을 예측)
    def fit(self, X, y):
        self.classes_ = np.unique(y)
        return self

    def predict(self, X):
        return np.ones(len(X), dtype=int)

    def score(self, X, y):
        return float(((y == 1) & (self.predict(X) == 1)).sum() / max(int((y == 1).sum()), 1))

x10, y10 = np.arange(10.0).reshape(-1, 1), np.array([0, 1] * 5)
assert np.allclose(cross_val_score(Recall(), x10, y10, cv=5), 1.0, rtol=0, atol=0)
assert np.allclose(cross_val_score(Recall(), x10, y10, cv=5, scoring="accuracy"), 0.5, rtol=0, atol=0)
cv = check_cv(5, ytr, classifier=True)
assert isinstance(cv, StratifiedKFold) and cv.n_splits == 5 and cv.shuffle is False
hand = [float((logit().fit(Xtr[a], ytr[a]).predict(Xtr[b]) == ytr[b]).mean()) for a, b in cv.split(Xtr, ytr)]
assert np.allclose(cross_val_score(logit(), Xtr, ytr), hand, rtol=0, atol=1e-12)

# 데모의 숫자: 행 300, 이탈 비율 0.33, 훈련 225·테스트 75(층화라 훈련·테스트의 이탈 비율이 같은 반올림값), 선택은 로지스틱(10행 이상의 평균 차이)
assert X.shape == (300, 5) and round(float(y.mean()), 2) == 0.33 and (len(ytr), len(yte)) == (225, 75)
assert round(float(ytr.mean()), 2) == round(float(yte.mean()), 2) == 0.33
cvs = {k: cross_val_score(m, Xtr, ytr, cv=5) for k, m in (("기준선", DummyClassifier(strategy="most_frequent")), ("로지스틱", logit()), ("트리", tree()), ("포레스트", forest()))}
means = {k: round(float(v.mean()), 3) for k, v in cvs.items()}
assert means == {"기준선": 0.671, "로지스틱": 0.796, "트리": 0.716, "포레스트": 0.747}
assert float(cvs["로지스틱"].mean() - cvs["포레스트"].mean()) > 10 / 225 - 1e-9
# Q3 기준선: 늘 다수 클래스(0)를 내므로 정확도는 0의 비율이고 재현율은 0. 정밀도는 양성 예측이 없어 정의되지 않으므로 점수로 쓰지 않았다
base = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
assert set(base.predict(Xte).tolist()) == {0} and round(float(base.score(Xte, yte)), 3) == round(float((yte == 0).mean()), 3) == 0.667
assert (np.r_[np.zeros(90), np.ones(10)] == 0).mean() == 0.9  # 이탈 10%이면 늘 0은 0.9(산수)
# 최종 평가: 선택한 로지스틱을 훈련 전체로 맞춰 테스트에서 한 번. 정확도 0.747은 기준선보다 6행 더 맞춘 것이고 재현율은 절반 미만
pred = logit().fit(Xtr, ytr).predict(Xte)
assert round(float((pred == yte).mean()), 3) == 0.747 and round(float(pred[yte == 1].mean()), 3) == 0.48
assert int((pred == yte).sum()) - int((yte == 0).sum()) == 6 and round(1 / 75, 3) == 0.013
# 과적합 점검 문장: 훈련 정확도 0.8과 교차검증 평균의 차이는 0.004(복잡도를 바꾼 비교가 아니므로 과적합 여부는 단언하지 않는다). Q4: 같은 분할에서 포레스트의 테스트 정확도는 0.773
cvm = float(cross_val_score(logit(), Xtr, ytr, cv=5).mean())
assert round(float(logit().fit(Xtr, ytr).score(Xtr, ytr)) - cvm, 3) == 0.004
assert round(float(forest().fit(Xtr, ytr).score(Xte, yte)), 3) == 0.773

# 테스트가 작을 때의 변동: 같은 표·같은 모델에서 분할 시드 30개의 테스트 정확도는 넓게 퍼졌다
accs = [float(logit().fit(a, c).score(b, d)) for a, b, c, d in (split(X, y, rs) for rs in range(30))]
assert round(min(accs), 2) == 0.65 and round(max(accs), 2) == 0.85

# 이 훈련 세트의 트리 교차검증 점수(관측된 폴드 점수)는 random_state 0~9에서 같았다. 동점 처리 자체의 독립성까지 입증하지는 않는다. 포레스트는 시드마다 달랐다
assert all(np.array_equal(cross_val_score(tree(rs), Xtr, ytr, cv=5), cvs["트리"]) for rs in range(10))
fr = [float(cross_val_score(forest(rs), Xtr, ytr, cv=5).mean()) for rs in range(3)]
assert max(fr) - min(fr) > 0.005 and min(fr) > means["기준선"] and max(fr) < means["로지스틱"] + 0.03

# 데이터 시드 6개: 로지스틱 우세는 선형 로그 오즈 때문이다. 교차검증 선택이 테스트 최고가 아닌 시드가 있고, 포레스트가 테스트에서 로지스틱을 이긴 시드도 있다
picks, tbest, miss, f_win, cv_ties, te_ties, solo = [], [], 0, 0, 0, 0, 0
for s in range(6):
    A, B, c, d = split(*customers(s))
    ms = {"로지스틱": logit(), "트리": tree(), "포레스트": forest()}
    cm = {k: cross_val_score(m, A, c, cv=5).mean() for k, m in ms.items()}
    tm = {k: m.fit(A, c).score(B, d) for k, m in ms.items()}
    b = max(cm, key=cm.get)
    picks.append(b)  # 평균이 같으면 max는 앞선 후보(로지스틱)를 고른다
    tbest.append(max(tm, key=tm.get))
    cv_ties += sum(np.isclose(v, cm[b], rtol=0, atol=1e-9) for v in cm.values()) > 1
    te_ties += sum(np.isclose(v, max(tm.values()), rtol=0, atol=1e-9) for v in tm.values()) > 1
    solo += tm["포레스트"] > max(tm["로지스틱"], tm["트리"])
    miss += tm[b] < max(tm.values())
    f_win += tm["포레스트"] > tm["로지스틱"]
assert picks.count("로지스틱") >= 6 and len(set(tbest)) >= 2  # 교차검증 선택은 거의 로지스틱이지만 테스트 최고 모델은 시드마다 달랐다
assert miss >= 1 and f_win >= 1
assert (cv_ties, te_ties, solo) == (1, 1, 2)  # 교차검증 1시드·테스트 1시드는 최고가 동점, 포레스트가 단독 최고인 시드 2개

# 지표 선택(실습): 정확도로 고르면 기본, 재현율로 고르면 균형. 훈련 세트의 교차검증으로만 비교한다
res = {k: cross_validate(m, Xtr, ytr, cv=5, scoring=["accuracy", "recall"]) for k, m in (("기본", logit()), ("균형", logit(class_weight="balanced")))}
acc = {k: float(v["test_accuracy"].mean()) for k, v in res.items()}
rec = {k: float(v["test_recall"].mean()) for k, v in res.items()}
assert acc["기본"] - acc["균형"] > 0.02 and rec["균형"] - rec["기본"] > 0.05
assert (round(acc["기본"], 3), round(rec["기본"], 3), round(acc["균형"], 3), round(rec["균형"], 3)) == (0.796, 0.648, 0.756, 0.743)

# 분할 전 표준화는 누수 절차다: 전체 평균은 훈련 평균과 다르다(테스트 행의 정보가 들어감). 점수 차이의 방향은 단언하지 않는다
Xs = StandardScaler().fit_transform(X)
A, B, c, d = split(Xs, y)
assert not np.allclose(X.mean(axis=0), Xtr.mean(axis=0), rtol=0, atol=1e-6)
leak, proper = round(float(LogisticRegression().fit(A, c).score(B, d)), 3), round(float(logit().fit(Xtr, ytr).score(Xte, yte)), 3)
print("교차검증 평균", means, "| 포레스트 random_state 3개의 평균", [round(f, 3) for f in fr])
print("데이터 시드 6개: 교차검증 선택", picks, "| 테스트 최고", tbest, "| 선택이 테스트 최고가 아닌 시드 수", miss)
print("테스트 정확도: 훈련으로만 표준화", proper, "| 분할 전 전체로 표준화", leak, "| 분할 시드 30개의 범위", round(min(accs), 2), round(max(accs), 2))
