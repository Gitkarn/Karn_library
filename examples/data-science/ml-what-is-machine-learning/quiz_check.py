# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 각 문장은 아래의 데이터와 시드에서만 확인한 것이고 일반 정리로 쓰지 않는다. 난수 값 자체는 찍지 않고 불변식만 단언한다.
import numpy as np

price = np.array([1.4, 1.8, 2.0, 2.5, 2.7, 3.1, 3.5, 4.0, 4.3, 4.8])
spam = np.array([0, 0, 1, 0, 0, 1, 0, 0, 1, 1])

# Q1 (16강 복습): f(x) = (x - 3)², x = 0, lr = 0.1
assert abs(0.0 - 0.1 * 2 * (0.0 - 3) - 0.6) < 1e-12

# 예측 문제와 Q3: 레이블 [1, 2, 6]에서 상수 c의 MSE는 평균 3에서 최소이고 그 값은 분산 14/3
y3 = np.array([1.0, 2.0, 6.0])
grid = np.linspace(-2.0, 10.0, 1201)
mses = np.array([((y3 - c) ** 2).mean() for c in grid])
assert abs(grid[mses.argmin()] - 3.0) < 1e-9 and abs(mses.min() - 14 / 3) < 1e-12 and abs(y3.var() - 14 / 3) < 1e-12
assert (mses[np.abs(grid - 3.0) > 1e-9] > 14 / 3).all()  # 다른 c는 모두 더 크다(격자에서)

# 이론 2: 훈련 MSE가 최소인 상수는 훈련 평균, 그때의 MSE는 분산(ddof=0). 자기 데이터에서만 성립한다
c = price.mean()
assert abs(((price - c) ** 2).mean() - price.var()) < 1e-12
assert all(((price - d) ** 2).mean() > price.var() for d in (c - 0.1, c + 0.1))
# 다수결: 레이블을 센 이 데이터에서 정확도를 가장 높이는 상수 레이블이고 정확도는 0.6(= 6:4의 큰 쪽), 같은 개수면 np.bincount의 argmax는 작은 레이블
assert [float((spam == k).mean()) for k in (0, 1)] == [0.6, 0.4] and int(np.bincount(spam).argmax()) == 0
assert int(np.bincount(np.array([0, 0, 1, 1])).argmax()) == 0
# Q4: 훈련의 다수결 레이블이 7:3인 테스트의 다수 레이블과 같으면 기준선의 정확도는 0.7이라 정확도 0.7인 모델은 기준선보다 낫다고 말할 수 없다
y73 = np.array([0] * 7 + [1] * 3)
assert float((y73 == np.bincount(y73).argmax()).mean()) == 0.7

# Q2: 레이블이 0/1이어도 범주의 이름표다. 값의 크기 비교나 평균(예: 0.5)은 클래스의 뜻이 없다(서술만 하며 단언하지 않는다)

# 이론 3: 면적 순 데이터를 순서대로 자르면 훈련·테스트 평균이 치우친다
tr, te = np.arange(6), np.arange(6, 10)
assert round(float(price[tr].mean()), 2) == 2.25 and round(float(price[te].mean()), 2) == 4.15
assert round(float(((price[te] - price[tr].mean()) ** 2).mean()), 2) == 3.83

# 시드 고정 permutation: 같은 시드는 같은 분리, 시드 0~49 각각에서 6/2/2이고 겹치지 않고 전부 포함, 그 시드들에서 테스트 세트가 여러 가지 나온다
def split(n, seed):
    perm = np.random.default_rng(seed).permutation(n)
    return perm[:6], perm[6:8], perm[8:]

a, b = split(10, 0), split(10, 0)
assert all((u == v).all() for u, v in zip(a, b))
tests = set()
for seed in range(50):
    tr_i, va_i, te_i = split(10, seed)
    assert [len(tr_i), len(va_i), len(te_i)] == [6, 2, 2]
    assert sorted(np.concatenate([tr_i, va_i, te_i]).tolist()) == list(range(10))
    c = price[tr_i].mean()
    mse = ((price[te_i] - c) ** 2).mean()
    # 항등식: MSE = 테스트 분산 + (테스트 평균 - c)², 그래서 테스트 MSE >= 테스트 분산이고 같으려면 평균이 같아야 한다
    assert abs(mse - (price[te_i].var() + (price[te_i].mean() - c) ** 2)) < 1e-12 and mse >= price[te_i].var() - 1e-12
    tests.add(tuple(sorted(te_i.tolist())))
assert len(tests) > 10  # 시드에 따라 테스트 세트가 여러 가지

# Q5: 레이블과 무관한 무작위 모델 50개 중 테스트 점수가 가장 높은 것을 고르는 시행을 300번 하면, 이 시드에서 고른 모델의 테스트 정확도 평균이 새 데이터 정확도 평균(0.5와 0.03 미만 차이)보다 높게 나왔다
rng = np.random.default_rng(1)
best, fresh = [], []
for _ in range(300):
    y_te, y_new = rng.integers(0, 2, 20), rng.integers(0, 2, 20)
    preds = rng.integers(0, 2, (50, 20))  # 각 행이 특성과 무관하게 찍은 모델 하나의 예측
    accs = (preds == y_te).mean(axis=1)
    best.append(accs.max())
    fresh.append((preds[accs.argmax()] == y_new).mean())
assert np.mean(best) > 0.65 and abs(np.mean(fresh) - 0.5) < 0.03
print("quiz ok")
