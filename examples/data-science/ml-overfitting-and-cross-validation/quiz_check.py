# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 각 문장은 아래의 데이터·시드·설정에서 확인한 관측이고 일반 정리로 쓰지 않는다. 경계 반례(검증 점수가 훈련보다 높은 시드, 표본 수가 폴드 수보다 작음,
# 클래스 표본 수가 폴드 수보다 작음, 층화 불가능, 섞는 시드에 따라 달라지는 선택, 교차검증이 모델을 바꾸지 않음)를 함께 확인한다.
# 난수는 default_rng 시드로 만들고 KFold의 섞기에는 random_state를 준다. 부동소수 값은 rtol=0과 atol로 절대 차이만 쓴다. 경고는 catch_warnings 안에서만 일으킨다.
import warnings

import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.model_selection import KFold, StratifiedKFold, check_cv, cross_val_score, cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.utils.validation import check_is_fitted

def sine(seed, n):
    r = np.random.default_rng(seed)
    x = r.uniform(-1, 1, n)
    return x.reshape(-1, 1), np.sin(3 * x) + 0.3 * r.standard_normal(n)

def poly(d, scale=False):
    steps = [StandardScaler()] if scale else []
    return make_pipeline(*steps, PolynomialFeatures(d, include_bias=False), LinearRegression())

def close(a, b, atol=1e-9):
    return bool(np.allclose(a, b, rtol=0, atol=atol))

# 23강 복습(Q1): 레이블 [0,0,0,0,1,1]의 지니는 1 - ((2/3)^2 + (1/3)^2) = 4/9
p = np.bincount([0, 0, 0, 0, 1, 1]) / 6
assert abs((1 - float((p ** 2).sum())) - 4 / 9) < 1e-12

# 차수와 점수(시드 0): 훈련 R²는 차수가 커지며 줄지 않았고 검증 R²는 차수 3에서 최고, 차수 9에서 음수. 조건수는 작아 이 값은 계산 오차에 좌우되지 않는다
X, y = sine(0, 15)
Xv, yv = sine(500, 300)
allv = [(poly(d).fit(X, y).score(X, y), poly(d).fit(X, y).score(Xv, yv)) for d in range(1, 10)]
tv = [(round(allv[d - 1][0], 2), round(allv[d - 1][1], 2)) for d in (1, 2, 3, 9)]
assert tv == [(0.67, 0.39), (0.67, 0.38), (0.91, 0.84), (0.95, -2.15)]
# 과적합은 후보 집합의 최고점이 아니라 '훈련 점수는 높고 검증 점수는 낮은 패턴'으로 정의하고, 이 예에서는 검증이 가장 높은 차수 3(둘째와 0.01 이상 차이)과의 비교로 그 패턴을 보인다.
# 차수 2는 차수 1보다 훈련은 높고 검증은 낮아 단순 비교만으로는 과적합으로 오판되지만 차수 3보다 훈련·검증이 모두 낮은 과소적합이다.
# 차수 9의 두 점수는 후보에서 차수 3을 빼도 같다(점수는 각 차수를 따로 학습해 구한다)
vals = sorted(range(9), key=lambda i: -allv[i][1])
assert vals[0] == 2 and allv[2][1] - allv[vals[1]][1] > 0.01
assert allv[1][0] > allv[0][0] and allv[1][1] < allv[0][1]
assert allv[1][0] < allv[2][0] and allv[1][1] < allv[2][1] and allv[0][0] < allv[2][0] and allv[0][1] < allv[2][1]
assert allv[8][0] > allv[2][0] and allv[8][1] < allv[2][1]  # 차수 9: 더 복잡하고 훈련은 높고 검증은 낮다 = 과적합
assert np.linalg.cond(PolynomialFeatures(9).fit_transform(X)) < 1e4
# 시드 0의 훈련 오차 제곱합은 차수 1, 2, 3, 9에서 2.28088, 2.27878, 0.64607, 0.34358(늘지 않음)
sse = [float(((y - poly(d).fit(X, y).predict(X)) ** 2).sum()) for d in (1, 2, 3, 9)]
assert close(sse, [2.28088, 2.27878, 0.64607, 0.34358], 1e-4) and all(p_ >= q_ for p_, q_ in zip(sse, sse[1:]))
# 20개 시드의 같은 비교: 차수 1~9의 훈련 R²는 줄지 않았고(정확한 최소제곱에서 모델이 포함 관계면 훈련 오차 제곱합은 늘지 않고 줄어들 수 있다),
# 차수 9의 검증 R²는 모두 차수 3보다 낮았다. 검증 R²가 훈련 R²보다 높은 시드도 있었다(차수 3에서 시드 4와 6)
val_gt_train, nine_lt_three, gaps_vt = [], 0, []
for s in range(20):
    A, a = sine(s, 15)
    B, b = sine(500 + s, 300)
    sc = [(poly(d).fit(A, a).score(A, a), poly(d).fit(A, a).score(B, b)) for d in range(1, 10)]
    assert all(p_[0] <= q_[0] + 1e-9 for p_, q_ in zip(sc, sc[1:]))
    nine_lt_three += sc[8][1] < sc[2][1]
    gaps_vt.append(sc[2][1] - sc[2][0])
    if sc[2][1] > sc[2][0]:
        val_gt_train.append(s)
assert nine_lt_three == 20 and val_gt_train == [4, 6] and min(abs(g_) for g_ in gaps_vt) > 1e-3  # 훈련·검증 점수가 가까운 시드가 없다

# 분할 한 번의 변동: 같은 30행을 20:10으로 나누는 10가지의 차수 3 검증 R²
X30, y30 = sine(1, 30)
one = []
for s in range(10):
    A, B, a, b = train_test_split(X30, y30, test_size=10, random_state=s)
    one.append(poly(3).fit(A, a).score(B, b))
assert (round(min(one), 2), round(max(one), 2)) == (0.67, 0.91)

# KFold 손계산: 값 1..10, 섞지 않은 5겹의 테스트 폴드는 [0,1], [2,3], ...이고 훈련 평균 6.5, 6, 5.5, 5, 4.5로 예측하면 폴드 MSE는 25.25, 6.5, 0.25, 6.5, 25.25, 평균 12.75.
# scoring="neg_mean_squared_error"의 반환은 부호가 바뀐 [-25.25, -6.5, -0.25, -6.5, -25.25], 평균 -12.75
v = np.arange(1, 11, dtype=float)
folds = list(KFold(5).split(v))
assert [te.tolist() for _, te in folds][:2] == [[0, 1], [2, 3]]
hand = [float(np.mean((v[te] - v[tr].mean()) ** 2)) for tr, te in folds]
assert hand == [25.25, 6.5, 0.25, 6.5, 25.25] and float(np.mean(hand)) == 12.75
neg = cross_val_score(DummyRegressor(), v.reshape(-1, 1), v, cv=KFold(5), scoring="neg_mean_squared_error")
assert neg.tolist() == [-25.25, -6.5, -0.25, -6.5, -25.25] and float(neg.mean()) == -12.75 and close(-neg, hand, 1e-12)
# 섞어도 모든 인덱스가 테스트 폴드에 정확히 한 번 들어가고, random_state가 같으면 같은 분할이다. 이 10개 값에서는 시드 0과 1의 분할이 달랐지만 다른 시드가 다른 분할을 낸다는 보장은 없다:
# 값 4개를 KFold(2, shuffle=True)로 나누면 시드 0, 1, 2가 같은 분할(폴드 순서만 다를 수 있음)이다
sh = [te.tolist() for _, te in KFold(5, shuffle=True, random_state=0).split(v)]
assert sorted(sum(sh, [])) == list(range(10)) and sh == [te.tolist() for _, te in KFold(5, shuffle=True, random_state=0).split(v)]
assert sh != [te.tolist() for _, te in KFold(5, shuffle=True, random_state=1).split(v)]
assert len({frozenset(frozenset(te.tolist()) for _, te in KFold(2, shuffle=True, random_state=s).split(np.arange(4))) for s in (0, 1, 2)}) == 1
# 경계: 표본 수가 폴드 수보다 작거나 폴드 수가 2 미만이면 오류다
for bad in (lambda: list(KFold(5).split(np.arange(4))), lambda: KFold(1)):
    try:
        bad()
        raise AssertionError("오류가 나지 않음")
    except ValueError:
        pass

# 기본값: 분류기는 층화 k-겹(섞지 않음)과 정확도, 회귀는 일반 k-겹(섞지 않음)과 R², cv=5
assert isinstance(check_cv(5, [0, 1] * 10, classifier=True), StratifiedKFold) and type(check_cv(5, [0.5, 1.5] * 10, classifier=False)) is KFold
assert not check_cv(5, [0, 1] * 10, classifier=True).shuffle and not check_cv(5, [0, 1] * 10, classifier=False).shuffle
r = np.random.default_rng(1)
Xc = r.standard_normal((60, 2))
yc = ((Xc[:, 0] + 0.5 * r.standard_normal(60)) > 0).astype(int)
auto = cross_val_score(LogisticRegression(), Xc, yc)
hand_c = [LogisticRegression().fit(Xc[tr], yc[tr]).score(Xc[te], yc[te]) for tr, te in StratifiedKFold(5).split(Xc, yc)]
assert len(auto) == 5 and close(auto, hand_c, 1e-12)
Xr, yr = sine(2, 40)
auto_r = cross_val_score(LinearRegression(), Xr, yr)
hand_r = [LinearRegression().fit(Xr[tr], yr[tr]).score(Xr[te], yr[te]) for tr, te in KFold(5).split(Xr)]
assert close(auto_r, hand_r, 1e-12)

# 층화: 양성 10%가 끝에 몰린 100행에서 섞지 않은 KFold는 폴드 양성 수가 [0,0,0,0,10], StratifiedKFold는 [2,2,2,2,2]
lab = np.r_[np.zeros(90, dtype=int), np.ones(10, dtype=int)]
idx = np.arange(100).reshape(-1, 1)
assert [int(lab[te].sum()) for _, te in KFold(5).split(idx)] == [0, 0, 0, 0, 10]
assert [int(lab[te].sum()) for _, te in StratifiedKFold(5).split(idx, lab)] == [2, 2, 2, 2, 2]
# 층화는 나누어떨어지지 않으면 폴드 비율이 달라질 수 있다: 양성 6개, 음성 4개 10행을 4겹으로 나누면 폴드 크기 3, 3, 2, 2에 양성 2, 2, 1, 1개다(나누어떨어지는 양성 2개, 음성 2개 4행 2겹은 폴드마다 1개로 같다)
ys = np.array([1] * 6 + [0] * 4)
assert sorted((int(ys[te].sum()), len(te)) for _, te in StratifiedKFold(4).split(np.zeros((10, 1)), ys)) == [(1, 2), (1, 2), (2, 3), (2, 3)]
assert [int(t_.sum()) for t_ in (np.array([1, 1, 0, 0])[te] for _, te in StratifiedKFold(2).split(np.zeros((4, 1)), [1, 1, 0, 0]))] == [1, 1]
# 경계: 어떤 클래스의 표본 수가 폴드 수보다 작으면 UserWarning이고 그 클래스가 없는 테스트 폴드가 생긴다. 모든 클래스가 폴드 수보다 작으면 층화할 수 없어 오류다
l3 = np.r_[np.zeros(97, dtype=int), np.ones(3, dtype=int)]
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    f3 = list(StratifiedKFold(5).split(idx, l3))
assert [type(m.message).__name__ for m in w] == ["UserWarning"] and [int(l3[te].sum()) for _, te in f3] == [0, 0, 1, 1, 1]
try:
    list(StratifiedKFold(3).split(np.arange(4), np.array([0, 1, 0, 1])))
    raise AssertionError("오류가 나지 않음")
except ValueError:
    pass

# 교차검증은 평가일 뿐 모델을 바꾸지 않는다: cross_val_score는 넘긴 모델을 학습시키지 않고, 그 뒤의 fit 결과도 같다
m1, m2 = LinearRegression(), LinearRegression()
cross_val_score(m1, Xr, yr)
try:
    check_is_fitted(m1)
    raise AssertionError("학습되어 있음")
except Exception as e:
    assert type(e).__name__ == "NotFittedError"
assert close(m1.fit(Xr, yr).coef_, m2.fit(Xr, yr).coef_, 1e-12) and close(m1.intercept_, m2.intercept_, 1e-12)

# 하이퍼파라미터 선택: 100행에서 테스트 40행을 먼저 떼고 훈련 60행만으로 차수를 고른다. 섞는 시드 0에서는 3이지만 시드 10개로는 3, 5, 8이 섞여 나온다
Xa, ya = sine(3, 100)
Xtr, Xte, ytr, yte = train_test_split(Xa, ya, test_size=0.4, random_state=0)
kf = KFold(5, shuffle=True, random_state=0)
stats = {d: cross_val_score(poly(d, True), Xtr, ytr, cv=kf) for d in (1, 2, 3, 5, 8)}
assert [round(float(s.mean()), 2) for s in stats.values()] == [0.49, 0.41, 0.83, 0.81, 0.74]
assert [round(float(s.std()), 2) for s in stats.values()] == [0.15, 0.22, 0.06, 0.09, 0.12]
assert max(stats, key=lambda d: stats[d].mean()) == 3
assert stats[3].mean() - stats[5].mean() < min(stats[3].std(), stats[5].std())  # 차수 3과 5의 평균 차이(0.02)는 폴드 표준편차보다 작다(이것이 우열의 통계적 기준은 아니다: 점수가 같은 분할에서 짝지어지고 훈련 폴드가 겹친다)
test_r2 = poly(3, True).fit(Xtr, ytr).score(Xte, yte)
assert round(test_r2, 2) == 0.87 and abs(test_r2 - stats[3].mean()) > 0.01  # 교차검증 평균과 테스트 점수는 다른 값이다
picks, top_gaps = [], []
for s in range(10):
    mm = {d: cross_val_score(poly(d, True), Xtr, ytr, cv=KFold(5, shuffle=True, random_state=s)).mean() for d in (1, 2, 3, 5, 8)}
    picks.append(max(mm, key=mm.get))
    top = sorted(mm.values())[::-1]
    top_gaps.append(float(top[0] - top[1]))
assert sorted(picks) == [3, 3, 3, 5, 5, 8, 8, 8, 8, 8]
assert min(top_gaps) > 1e-3 and stats[3].mean() - stats[5].mean() > 1e-3  # 선택은 근소한 동점에 의존하지 않는다

# 파이프라인: 폴드마다 표준화 평균은 그 폴드의 훈련 행 평균이고 전체 평균과 다르다. 이 예(규제 없는 선형회귀, 열 독립, 표본 수 48 > 열 수)에서는 전체로 먼저 표준화해도 점수가 같았다(관측).
# 이 불변은 조건부 결과다(절편 포함, 열 독립, 정확한 계산). 아래 반례 둘: 절편이 없으면 열 독립이어도 표준화가 예측을 바꾸고,
# 절편 포함 열 수보다 표본이 적어 해가 유일하지 않으면 표준화 통계에 따라 새 점의 예측이 달라질 수 있다(훈련 레이블이 [0, 0]이면 해가 유일하지 않아도 같다)
res = cross_validate(poly(3, True), Xtr, ytr, cv=kf, return_estimator=True)
for (tr, _), e in zip(kf.split(Xtr), res["estimator"]):
    assert close(e[0].mean_, Xtr[tr].mean(0), 1e-12) and not close(e[0].mean_, Xtr.mean(0), 1e-12)
manual = []
for tr, te in kf.split(Xtr):
    sc_ = StandardScaler().fit(Xtr[tr])
    manual.append(LinearRegression().fit(PolynomialFeatures(3, include_bias=False).fit_transform(sc_.transform(Xtr[tr])), ytr[tr]).score(PolynomialFeatures(3, include_bias=False).fit_transform(sc_.transform(Xtr[te])), ytr[te]))
assert close(res["test_score"], manual, 1e-9)
leaky = cross_val_score(poly(3), StandardScaler().fit_transform(Xtr), ytr, cv=kf)
assert close(leaky, res["test_score"], 1e-9)
x4, y4 = np.arange(4.0).reshape(-1, 1), np.array([0.0, 1.0, 4.0, 9.0])
pf = PolynomialFeatures(2, include_bias=False)
outs = []
for sc_ in (StandardScaler().fit(x4[:2]), StandardScaler().fit(x4)):
    Ftr, Fte = pf.fit_transform(sc_.transform(x4[:2])), pf.fit_transform(sc_.transform(x4[2:]))
    Aug = np.c_[np.ones(2), Ftr]  # 절편 열을 포함한 설계 행렬: 열 3개, 훈련 2점이라 랭크 2 < 3
    assert Aug.shape == (2, 3) and np.linalg.matrix_rank(Aug) == 2
    outs.append(LinearRegression().fit(Ftr, y4[:2]).predict(Fte))
assert close(outs[0], [2.0, 3.0], 1e-6) and close(outs[1], [1.2381, 0.71429], 1e-4) and not close(outs[0], outs[1], 1e-3)
x3, y3 = np.array([[1.0], [2.0], [3.0]]), np.array([1.0, 2.0, 3.0])
z3 = StandardScaler().fit_transform(x3)
assert close(LinearRegression(fit_intercept=False).fit(x3, y3).predict(x3), [1, 2, 3], 1e-9) and close(LinearRegression(fit_intercept=False).fit(z3, y3).predict(z3), [-1, 0, 1], 1e-9)
assert close(LinearRegression().fit(x3, y3).predict(x3), LinearRegression().fit(z3, y3).predict(z3), 1e-9)  # 같은 데이터에 절편을 두면 예측이 같다
for sc_ in (StandardScaler().fit(x4[:2]), StandardScaler().fit(x4)):
    assert close(LinearRegression().fit(pf.fit_transform(sc_.transform(x4[:2])), [0.0, 0.0]).predict(pf.fit_transform(sc_.transform(x4[2:]))), [0, 0], 1e-9)
# 수치 랭크는 단위(스케일)에 따라 달라질 수 있다: 같은 열 구조[1, x, x^2]의 랭크가 x를 1e-9배 하면 3에서 2로 보인다
xs = np.linspace(0, 1, 10)
assert np.linalg.matrix_rank(np.c_[np.ones(10), xs, xs ** 2]) == 3 and np.linalg.matrix_rank(np.c_[np.ones(10), xs * 1e-9, (xs * 1e-9) ** 2]) == 2
# 규제가 있는 Ridge(alpha=1.0, 차수 5)에서는 전체로 먼저 표준화한 점수와 폴드 안에서 표준화한 점수가 다르다
def ridge5(scale):
    steps = [StandardScaler()] if scale else []
    return make_pipeline(*steps, PolynomialFeatures(5, include_bias=False), Ridge(alpha=1.0))
gap_r = np.abs(cross_val_score(ridge5(True), Xtr, ytr, cv=kf) - cross_val_score(ridge5(False), StandardScaler().fit_transform(Xtr), ytr, cv=kf)).max()
assert gap_r > 0.01

print("차수 1, 2, 3, 9의 (훈련, 검증) R²", tv, "| 차수 9 검증 < 차수 3 검증인 시드", nine_lt_three, "| 검증 > 훈련인 시드", val_gt_train)
print("KFold 손계산 폴드 MSE", hand, "평균", float(np.mean(hand)))
print("고른 차수", sorted(picks), "| 교차검증 평균 0.83, 테스트", round(test_r2, 2))
