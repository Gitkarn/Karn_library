# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 각 문장은 아래의 데이터와 점수에서 확인한 관측이고 일반 정리로 쓰지 않는다. 경계 반례(TP + FP = 0이라 정밀도가 정의되지 않음, 양성이 없어 재현율이 정의되지 않음,
# 상수 예측기, 레이블이 한 종류뿐, 임계값 극단, 복사본이 한쪽에만 있음)를 함께 확인한다. 부동소수 값은 허용 오차로 비교하고(rtol=0과 atol로 절대 차이만 쓴다)
# 난수는 default_rng 시드로 만들되 값 자체를 찍지 않고 불변식과 평균 비교만 확인한다. 경고를 일으키는 호출은 catch_warnings 안에서만 한다.
import itertools
import warnings

import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score

def counts(y, pred):
    return (int(((pred == 1) & (y == 1)).sum()), int(((pred == 1) & (y == 0)).sum()),
            int(((pred == 0) & (y == 1)).sum()), int(((pred == 0) & (y == 0)).sum()))

def ratio(a, b):
    return None if b == 0 else a / b

def metrics(y, pred):
    tp, fp, fn, tn = counts(y, pred)
    return ratio(tp + tn, tp + fp + fn + tn), ratio(tp, tp + fp), ratio(tp, tp + fn), ratio(2 * tp, 2 * tp + fp + fn)

def quiet(f, *a, **k):  # 경고 없이 호출되는지 확인한다
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        return f(*a, **k)

# 21강 복습(Q1): 점수 -2의 확률은 0.119이고 z < 0이라 클래스 0. Q2: TP 3, FP 2, FN 1, TN 6이면 정밀도 0.6, 재현율 0.75
assert round(1 / (1 + float(np.exp(2.0))), 3) == 0.119
assert (ratio(3, 5), ratio(3, 4)) == (0.6, 0.75)
# 손계산: TP 2, FP 1, FN 2, TN 5 -> 정확도 7/10, 정밀도 2/3, 재현율 1/2, F1 4/7
y = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
pred = np.array([1, 1, 0, 0, 1, 0, 0, 0, 0, 0])
assert counts(y, pred) == (2, 1, 2, 5)
acc, prec, rec, f1 = metrics(y, pred)
assert (acc, rec) == (0.7, 0.5) and abs(prec - 2 / 3) < 1e-12 and abs(f1 - 4 / 7) < 1e-12
assert abs(f1 - 2 * prec * rec / (prec + rec)) < 1e-12  # 정밀도와 재현율이 모두 정의되고 합이 0이 아니면 조화평균과 같다
for fn_, want in ((accuracy_score, acc), (precision_score, prec), (recall_score, rec), (f1_score, f1)):
    assert abs(quiet(fn_, y, pred) - want) < 1e-12
cm = confusion_matrix(y, pred, labels=[0, 1])  # 행은 실제, 열은 예측: [[TN, FP], [FN, TP]]
assert cm.tolist() == [[5, 1], [2, 2]] and cm.sum() == len(y)

# 경계: 정밀도와 재현율이 0이어도 F1은 2TP/(2TP+FP+FN)=0으로 정의되지만 조화평균 식은 0/0이다
y0, p0 = np.array([1, 0]), np.array([0, 1])
assert counts(y0, p0) == (0, 1, 1, 0) and metrics(y0, p0)[1:] == (0.0, 0.0, 0.0) and quiet(f1_score, y0, p0) == 0.0

# 클래스 불균형: 양성 5%에서 늘 0을 내면 정확도 0.95, 재현율 0, 정밀도는 TP + FP = 0이라 정의되지 않는다
yr = np.r_[np.zeros(95, dtype=int), np.ones(5, dtype=int)]
zero = np.zeros(100, dtype=int)
assert metrics(yr, zero) == (0.95, None, 0.0, 0.0)
# 정의되지 않는 값을 sklearn은 zero_division의 약속 값으로 채우고, 기본값은 경고를 낸다(수학적 값이 아니다)
assert precision_score(yr, zero, zero_division=0) == 0.0 and precision_score(yr, zero, zero_division=1) == 1.0
with warnings.catch_warnings(record=True) as rec_w:
    warnings.simplefilter("always")
    precision_score(yr, zero)
assert [r.category.__name__ for r in rec_w] == ["UndefinedMetricWarning"]
# 양성이 하나도 없으면 재현율이 정의되지 않고, 예측도 없으면 F1도 정의되지 않는다(분모 2TP+FP+FN이 0). 라이브러리는 약속 값으로 채운다
assert metrics(zero, zero) == (1.0, None, None, None)
with warnings.catch_warnings():
    warnings.simplefilter("error")
    assert f1_score(zero, zero, zero_division=0) == 0.0 and f1_score(zero, zero, zero_division=1) == 1.0
    assert np.isnan(precision_score([0, 1], [0, 0], zero_division=np.nan))  # zero_division은 0, 1 외에 np.nan도 받는다
with warnings.catch_warnings(record=True) as rec_w:  # 기본 "warn"은 0을 주며 경고한다
    warnings.simplefilter("always")
    assert precision_score([0, 1], [0, 0]) == 0.0
assert [r.category.__name__ for r in rec_w] == ["UndefinedMetricWarning"]
# 균형 데이터에서는 늘 0을 내는 예측기의 정확도가 0.5
assert metrics(np.array([0, 1] * 5), np.zeros(10, dtype=int))[0] == 0.5
# 레이블이 한 종류뿐일 때 혼동행렬은 labels를 주지 않으면 1x1이고 경고가 난다
with warnings.catch_warnings(record=True) as rec_w:
    warnings.simplefilter("always")
    assert confusion_matrix(zero, zero).shape == (1, 1)
assert [r.category.__name__ for r in rec_w] == ["UserWarning"]
assert quiet(confusion_matrix, zero, zero, labels=[0, 1]).tolist() == [[100, 0], [0, 0]]

# 임계값: 점수 >= t이면 양성. 실제 양성이 있고 점수와 레이블이 고정이면 t가 커질 때 양성 예측 집합이 줄어드니 TP가 늘지 않아 재현율은 늘지 않는다
labels = np.array([1, 1, 0, 1, 0, 1, 0, 0, 0, 0])
score = np.array([0.95, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1])
grid = np.linspace(0.0, 1.0, 101)
recalls = [metrics(labels, (score >= t).astype(int))[2] for t in grid]
assert all(a >= b for a, b in zip(recalls, recalls[1:]))
for seed in range(50):  # 동점이 있는 점수(소수 한 자리)와 양성이 하나 이상인 레이블에서도 같다
    rng = np.random.default_rng(seed)
    s, l = np.round(rng.random(30), 1), rng.integers(0, 2, 30)
    if l.sum() == 0:
        continue
    r = [metrics(l, (s >= t).astype(int))[2] for t in grid]
    assert all(a >= b for a, b in zip(r, r[1:]))
# 정밀도의 방향은 점수와 레이블에 달렸다. 이 예에서는 t = 0.85, 0.75, 0.65에서 1, 2/3, 3/4로 오르내린다
prec_at = {t: metrics(labels, (score >= t).astype(int))[1] for t in (0.85, 0.75, 0.65, 0.45)}
assert prec_at[0.85] == 1.0 and abs(prec_at[0.75] - 2 / 3) < 1e-12 and prec_at[0.65] == 0.75 and abs(prec_at[0.45] - 2 / 3) < 1e-12
assert prec_at[0.85] > prec_at[0.75] < prec_at[0.65]
# 점수가 가장 높은 표본이 음성이면 높은 임계값의 정밀도가 오히려 낮을 수 있다
l2, s2 = np.array([0, 1, 1, 0]), np.array([0.9, 0.8, 0.7, 0.1])
assert metrics(l2, (s2 >= 0.85).astype(int))[1] == 0.0 and metrics(l2, (s2 >= 0.65).astype(int))[1] == 2 / 3
# 반례(본문의 둘째 예): 점수 [.9,.8,.7,.6], 레이블 [0,1,1,1]에서 t를 .6, .7, .8, .9로 올리면 정밀도가 .75, 2/3, .5, 0으로 매번 내려가고(실제 양성이 있어) 재현율은 늘지 않는다
s3, l3 = np.array([0.9, 0.8, 0.7, 0.6]), np.array([0, 1, 1, 1])
p3 = [metrics(l3, (s3 >= t).astype(int)) for t in (0.6, 0.7, 0.8, 0.9)]
assert [q[1] for q in p3] == [0.75, 2 / 3, 0.5, 0.0] and all(a[1] > b[1] for a, b in zip(p3, p3[1:]))
assert all(a[2] >= b[2] for a, b in zip(p3, p3[1:]))
# 극단: 점수가 모두 0 이상이면 t = 0에서 전부 양성이다. 첫 예는 정밀도 0.4(양성 비율)·재현율 1, 본문의 둘째 예는 정밀도 0.75·재현율 1이다
# 실제 양성이 없으면(점수 [.9,.8], 레이블 [0,0]) 전부 양성이어도 재현율은 정의되지 않고(None) sklearn은 zero_division 값(np.nan이면 NaN)을 준다
# t가 최대 점수보다 크면 양성 예측이 없어 정밀도는 정의되지 않는다
assert metrics(labels, (score >= 0.0).astype(int))[1:3] == (0.4, 1.0)
assert metrics(l3, (s3 >= 0.0).astype(int))[1:3] == (0.75, 1.0)
yn, sn = np.array([0, 0]), np.array([0.9, 0.8])
assert metrics(yn, (sn >= 0.0).astype(int))[2] is None and np.isnan(recall_score(yn, (sn >= 0.0).astype(int), zero_division=np.nan))
assert metrics(labels, (score >= 1.01).astype(int))[1:3] == (None, 0.0)
# t = 1.0이어도 반올림으로 p가 1.0이 된 표본은 양성이다(수학적으로 p < 1이어도)
assert 1 / (1 + np.exp(-40.0)) >= 1.0

# ROC-AUC: 양성 점수가 음성 점수보다 높을 확률(동점은 1/2). sklearn과 같다. 레이블이 한 종류뿐이면 정의되지 않는다
pos, neg = score[labels == 1], score[labels == 0]
auc = np.mean([(a > b) + 0.5 * (a == b) for a in pos for b in neg])
assert abs(auc - roc_auc_score(labels, score)) < 1e-12
with warnings.catch_warnings(record=True) as rec_w:
    warnings.simplefilter("always")
    assert np.isnan(roc_auc_score(zero, np.linspace(0, 1, 100)))
assert [r.category.__name__ for r in rec_w] == ["UndefinedMetricWarning"]

# 누수 1: 표준화 통계. 이 고정 예(훈련 [2..7], 테스트 [8, 30])에서 전체 통계는 훈련 통계와 달라 훈련 변환의 평균이 0이 아니고 테스트의 z-점수가 작아진다
x = np.array([2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 30.0])
tr = np.arange(6)
m_all, s_all, m_tr, s_tr = x.mean(), x.std(), x[tr].mean(), x[tr].std()
assert abs(((x[tr] - m_tr) / s_tr).mean()) < 1e-12 and abs(((x[tr] - m_all) / s_all).mean()) > 0.3
assert (30.0 - m_tr) / s_tr > 5 * (30.0 - m_all) / s_all
# 반례: 훈련 [-3, 3], 테스트 [-1, 1]에서는 어느 통계로 바꿔도 훈련 평균이 0이고, 테스트 |z|는 전체 통계에서 0.333에서 0.447로 오히려 커진다
xa = np.array([-3.0, 3.0, -1.0, 1.0])
assert abs(((xa[:2] - xa[:2].mean()) / xa[:2].std()).mean()) < 1e-12 and abs(((xa[:2] - xa.mean()) / xa.std()).mean()) < 1e-12
assert [round(float(abs(xa[2] - m_) / s_), 3) for m_, s_ in ((xa[:2].mean(), xa[:2].std()), (xa.mean(), xa.std()))] == [0.333, 0.447]
# 경계: 테스트 행이 훈련 행의 복사본이면 통계가 같아 값이 달라지지 않는다(통계가 새도 값이 안 바뀔 수 있다)
x2 = np.r_[x[tr], x[tr]]
assert abs(x2.mean() - m_tr) < 1e-12 and abs(x2.std() - s_tr) < 1e-12

# 누수 2: 복사본. 행마다 복사본이 하나씩 있는 16행에서 복사본이 훈련에 있으면 외우는 모델이 정확도 1.0, 복사본까지 테스트로 보내면 0.5
rows = np.array([[1, 2], [3, 1], [2, 2], [0, 3], [3, 3], [1, 0], [2, 1], [0, 0]])
X, yy = np.vstack([rows, rows]), np.r_[[1, 0, 0, 1, 1, 0, 1, 0], [1, 0, 0, 1, 1, 0, 1, 0]]
def lookup_accuracy(train, test):
    table = {tuple(r): l for r, l in zip(X[train].tolist(), yy[train].tolist())}
    major = int(yy[train].mean() >= 0.5)
    return float(np.mean([table.get(tuple(r), major) == l for r, l in zip(X[test].tolist(), yy[test].tolist())]))
for test, shared, want in ((np.arange(4), 4, 1.0), (np.r_[0:4, 8:12], 0, 0.5)):
    train = np.setdiff1d(np.arange(16), test)
    assert len({tuple(r) for r in X[train].tolist()} & {tuple(r) for r in X[test].tolist()}) == shared
    assert lookup_accuracy(train, test) == want

# 누수 3: 선택. 잡음 특성 p개 중 중심화 교차곱 합(표본 공분산에 비례)의 절댓값이 가장 큰 하나를 고를 때 테스트 행까지 보고 고르면 평균 정확도가 올라간다(이 설정의 관측)
# 이 기준은 열별 표준편차를 나누지 않아 Pearson 상관 순위와 다르다: 시드 3에서 이 기준의 열과 절대 상관 최대 열이 다르다
def selection_accuracy(seed, leaky, p=200):
    rng = np.random.default_rng(seed)
    Xr, yr = rng.standard_normal((20, p)), rng.integers(0, 2, 20)
    idx = np.arange(20) if leaky else np.arange(10)
    c = ((Xr[idx] - Xr[idx].mean(0)) * (yr[idx] - yr[idx].mean())[:, None]).sum(0)
    j = int(np.abs(c).argmax())
    return float(((np.sign(c[j]) * Xr[10:, j] > 0).astype(int) == yr[10:]).mean())
rng3 = np.random.default_rng(3)
X3, y3 = rng3.standard_normal((20, 200)), rng3.integers(0, 2, 20)
Xc3, yc3 = X3 - X3.mean(0), y3 - y3.mean()
cross3, pearson3 = np.abs((Xc3 * yc3[:, None]).sum(0)), np.abs((Xc3 * yc3[:, None]).sum(0) / np.sqrt((Xc3 ** 2).sum(0) * (yc3 ** 2).sum()))
assert int(cross3.argmax()) != int(pearson3.argmax())
leaky = float(np.mean([selection_accuracy(s, True) for s in range(200)]))
honest = float(np.mean([selection_accuracy(s, False) for s in range(200)]))
assert leaky > 0.7 and abs(honest - 0.5) < 0.1 and leaky > honest + 0.15
gaps = [float(np.mean([selection_accuracy(s, True, k) - selection_accuracy(s, False, k) for s in range(200)])) for k in (1, 10, 200)]
assert gaps[0] < gaps[1] < gaps[2]  # 후보 특성이 1, 10, 200개로 늘수록 격차가 커졌다(p = 1이어도 부호를 고르는 데 쓰여 0은 아니다)

# 누수 4: 시간 순서. 시간으로 자르면 훈련의 마지막 시각이 테스트의 처음보다 앞선다. 이 고정 번호 분할에서는 무작위 분할이 미래를 섞었다(섞일 수 있을 뿐이다)
t = np.arange(10)
assert t[:7].max() < t[7:].min()
assert t[np.array([0, 1, 3, 4, 6, 7, 9])].max() > t[np.array([2, 5, 8])].min()
# 반례: 10개 중 훈련 7개를 고르는 120개 조합 중 정확히 하나는 우연히 완전히 시간순이다
assert sum(max(c) < min(set(range(10)) - set(c)) for c in itertools.combinations(range(10), 7)) == 1 and len(list(itertools.combinations(range(10), 7))) == 120

print("TP, FP, FN, TN", counts(y, pred), "| F1 = 2TP/(2TP+FP+FN) =", round(f1, 3))
print("늘 0을 내는 예측기 (정확도, 정밀도, 재현율)", metrics(yr, zero)[:3])
print("임계값을 올려도 재현율이 늘지 않음", all(a >= b for a, b in zip(recalls, recalls[1:])), "| 정밀도 비단조", prec_at[0.85] > prec_at[0.75] < prec_at[0.65])
print("ROC-AUC가 양성>음성 확률과 같음", abs(auc - roc_auc_score(labels, score)) < 1e-12)
print("복사본이 훈련에 있으면", lookup_accuracy(np.setdiff1d(np.arange(16), np.arange(4)), np.arange(4)))
