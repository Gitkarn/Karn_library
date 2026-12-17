import numpy as np

spam = np.array([0, 0, 1, 0, 0, 1, 0, 0, 1, 1])
price = np.array([1.4, 1.8, 2.0, 2.5, 2.7, 3.1, 3.5, 4.0, 4.3, 4.8])

def split_indices(n, seed):
    perm = np.random.default_rng(seed).permutation(n)
    a, b = n * 6 // 10, n * 8 // 10  # 정수로 계산한다. n = 10이면 6, 8
    return perm[:a], perm[a:b], perm[b:]

def majority(y):
    return int(np.bincount(y).argmax())

train, val, test = split_indices(10, 0)
assert [len(train), len(val), len(test)] == [6, 2, 2]
assert sorted(np.concatenate([train, val, test]).tolist()) == list(range(10))  # 겹치지 않고 빠짐도 없다
print("분리 통과")
m = majority(spam)
print(m, float((spam == m).mean()))

for seed in range(100):  # 도전
    tr, _, te = split_indices(10, seed)
    c = price[tr].mean()
    assert float(((price[te] - c) ** 2).mean()) >= float(price[te].var()) - 1e-12
print("도전 통과")
