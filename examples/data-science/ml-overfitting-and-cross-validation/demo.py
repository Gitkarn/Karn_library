# 과적합과 교차검증: 차수별 훈련·검증 R², 한 번 분할의 변동, KFold 손계산, 층화, 교차검증으로 차수 고르기, 파이프라인
import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_score, cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

def sine(seed, n):  # y = sin(3x) + 잡음(표준편차 0.3), x는 [-1, 1]
    r = np.random.default_rng(seed)
    x = r.uniform(-1, 1, n)
    return x.reshape(-1, 1), np.sin(3 * x) + 0.3 * r.standard_normal(n)

def poly(d, scale=False):  # x, x^2, ..., x^d를 만들어 선형회귀를 맞추는 파이프라인(scale이면 맨 앞에서 표준화)
    steps = [StandardScaler()] if scale else []
    return make_pipeline(*steps, PolynomialFeatures(d, include_bias=False), LinearRegression())

X, y = sine(0, 15)
Xv, yv = sine(500, 300)
for d in (1, 2, 3, 9):  # 차수가 모델의 복잡도다. score는 R²
    m = poly(d).fit(X, y)
    print("차수", d, "| 훈련 R²", round(m.score(X, y), 2), "검증 R²", round(m.score(Xv, yv), 2))

X30, y30 = sine(1, 30)
one = []
for s in range(10):  # 같은 30행을 20:10으로 나누는 방법만 바꾼다
    A, B, a, b = train_test_split(X30, y30, test_size=10, random_state=s)
    one.append(poly(3).fit(A, a).score(B, b))
print("분할 10가지의 검증 R² 최소", round(min(one), 2), "최대", round(max(one), 2))

v = np.arange(1, 11, dtype=float)  # 손계산: 값 10개를 5겹으로 나누고, 훈련 폴드의 평균으로 예측해 폴드마다 MSE를 구한다
hand = []
for tr, te in KFold(5).split(v):  # 섞지 않으면 테스트 폴드는 [0, 1], [2, 3], ...
    hand.append(float(np.mean((v[te] - v[tr].mean()) ** 2)))
    print("테스트 인덱스", te.tolist(), "훈련 평균", float(v[tr].mean()), "폴드 MSE", hand[-1])
cvs = cross_val_score(DummyRegressor(), v.reshape(-1, 1), v, cv=KFold(5), scoring="neg_mean_squared_error")
print("폴드 MSE의 평균", float(np.mean(hand)), "| neg_mean_squared_error의 반환", cvs.tolist(), "평균", float(cvs.mean()), "| 부호를 바꾸면 손계산과 같음", bool(np.allclose(-cvs, hand, rtol=0, atol=1e-12)))

lab = np.r_[np.zeros(90, dtype=int), np.ones(10, dtype=int)]  # 양성이 10%이고 끝에 몰려 있다
idx = np.arange(100).reshape(-1, 1)
print("폴드마다 양성 수: KFold", [int(lab[te].sum()) for _, te in KFold(5).split(idx)], "| StratifiedKFold", [int(lab[te].sum()) for _, te in StratifiedKFold(5).split(idx, lab)])

r = np.random.default_rng(1)
Xc = r.standard_normal((60, 2))
yc = ((Xc[:, 0] + 0.5 * r.standard_normal(60)) > 0).astype(int)
auto = cross_val_score(LogisticRegression(), Xc, yc)  # 분류기의 기본: 층화 5겹(섞지 않음), 점수는 정확도
by_hand = [LogisticRegression().fit(Xc[tr], yc[tr]).score(Xc[te], yc[te]) for tr, te in StratifiedKFold(5).split(Xc, yc)]
print("기본 cross_val_score가 층화 5겹 정확도 직접 계산과 같음", bool(np.allclose(auto, by_hand, rtol=0, atol=1e-12)), "| 평균", round(float(auto.mean()), 2), "표준편차", round(float(auto.std()), 2))

Xa, ya = sine(3, 100)  # 먼저 테스트 40행을 떼어 두고, 나머지 60행에서만 교차검증으로 차수를 고른다
Xtr, Xte, ytr, yte = train_test_split(Xa, ya, test_size=0.4, random_state=0)
kf = KFold(5, shuffle=True, random_state=0)
means = {}
for d in (1, 2, 3, 5, 8):
    s = cross_val_score(poly(d, scale=True), Xtr, ytr, cv=kf)
    means[d] = float(s.mean())
    print("차수", d, "| 교차검증 R² 평균", round(means[d], 2), "표준편차", round(float(s.std()), 2))
best = max(means, key=means.get)
print("고른 차수", best, "| 훈련 60행으로 다시 맞춘 뒤 테스트 R²(한 번만 계산)", round(poly(best, scale=True).fit(Xtr, ytr).score(Xte, yte), 2))

picks = {}
for s in range(10):  # 섞는 시드만 바꿔 같은 선택을 되풀이한다
    m_ = {d: float(cross_val_score(poly(d, scale=True), Xtr, ytr, cv=KFold(5, shuffle=True, random_state=s)).mean()) for d in (1, 2, 3, 5, 8)}
    k = max(m_, key=m_.get)
    picks[k] = picks.get(k, 0) + 1
print("섞는 시드 10개로 고른 차수와 횟수", dict(sorted(picks.items())))

res = cross_validate(poly(best, scale=True), Xtr, ytr, cv=kf, return_estimator=True)  # 폴드마다 훈련 폴드로 맞춘 파이프라인
fold_ok = [bool(np.allclose(e[0].mean_, Xtr[tr].mean(0), rtol=0, atol=1e-12)) for (tr, _), e in zip(kf.split(Xtr), res["estimator"])]
print("폴드마다 표준화 평균이 그 폴드의 훈련 행 평균과 같음", fold_ok, "| 전체 훈련 행 평균과 같은 폴드 수", sum(bool(np.allclose(e[0].mean_, Xtr.mean(0), rtol=0, atol=1e-12)) for e in res["estimator"]))
lin_ok = cross_val_score(poly(3, scale=True), Xtr, ytr, cv=kf)  # 폴드 안에서 표준화
lin_leak = cross_val_score(poly(3), StandardScaler().fit_transform(Xtr), ytr, cv=kf)  # 전체 훈련 행으로 먼저 표준화(누수 절차)
def ridge5(scale):  # 규제가 있는 Ridge(alpha=1.0)로 차수 5
    steps = [StandardScaler()] if scale else []
    return make_pipeline(*steps, PolynomialFeatures(5, include_bias=False), Ridge(alpha=1.0))
rd_ok = cross_val_score(ridge5(True), Xtr, ytr, cv=kf)
rd_leak = cross_val_score(ridge5(False), StandardScaler().fit_transform(Xtr), ytr, cv=kf)
print("두 방식의 폴드 점수가 같음: LinearRegression", bool(np.allclose(lin_ok, lin_leak, rtol=0, atol=1e-9)), "| Ridge", bool(np.allclose(rd_ok, rd_leak, rtol=0, atol=1e-9)))

x4, y4 = np.arange(4.0).reshape(-1, 1), np.array([0.0, 1.0, 4.0, 9.0])  # 훈련 2점에 차수 2(열 3개)이면 해가 유일하지 않다
pred = {}
for name, sc in (("훈련 통계", StandardScaler().fit(x4[:2])), ("전체 통계", StandardScaler().fit(x4))):
    f = PolynomialFeatures(2, include_bias=False)
    pred[name] = LinearRegression().fit(f.fit_transform(sc.transform(x4[:2])), y4[:2]).predict(f.fit_transform(sc.transform(x4[2:]))).round(3).tolist()
print("표본 수 < 열 수일 때 뒤 두 점의 예측: 훈련 통계", pred["훈련 통계"], "전체 통계", pred["전체 통계"])
