# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
import itertools
import warnings

import numpy as np

a2 = np.array([[1, 2, 3], [4, 5, 6]])
assert a2.sum(axis=1).shape == (2,) and a2.sum(axis=0).shape == (3,)  # Q1: 3강 복습

x = np.array([3, 1, 2])
copy = np.sort(x)
assert copy.tolist() == [1, 2, 3] and x.tolist() == [3, 1, 2] and not np.shares_memory(x, copy)  # np.sort는 복사본
assert x.sort() is None and x.tolist() == [1, 2, 3]     # Q2: a.sort()는 제자리, 반환값 None
y = np.array([3, 1, 2])
y = y.sort()
assert y is None                                        # a = a.sort()는 a를 None으로 만든다
assert np.sort(np.array([3, 1, 2]))[::-1].tolist() == [3, 2, 1]  # 1차원의 내림차순
assert np.sort(np.array([[3, 1], [2, 0]]))[::-1].tolist() == [[0, 2], [1, 3]]  # 2차원에서는 행 순서만 뒤집힌다
m = np.array([[3, 1], [2, 0]])
assert np.sort(m).tolist() == [[1, 3], [0, 2]] and np.sort(m, axis=-1).tolist() == np.sort(m).tolist()  # 생략하면 마지막 축
assert np.sort(m, axis=0).tolist() == [[2, 0], [3, 1]] and np.sort(m, axis=None).tolist() == [0, 1, 2, 3]
try:
    m.copy().sort(axis=None)
    raise SystemExit("메서드 sort는 axis=None을 받지 않아 TypeError여야 한다")
except TypeError:
    pass                                                # 평탄화 정렬은 함수 np.sort만
assert np.argsort(m).tolist() == [[1, 0], [1, 0]] and np.argsort(m, axis=None).tolist() == [3, 1, 2, 0]  # 같은 기본값
m.sort(axis=0)
assert m.tolist() == [[2, 0], [3, 1]]                   # 제자리 정렬도 axis를 받는다

base = np.array([9, 4, 7, 4, 1])
assert np.array_equal(base[np.argsort(base)], np.sort(base))  # 1차원에서 a[argsort(a)] == sort(a)
days = np.array(["월", "화", "수", "목", "금"])
assert days[np.argsort(base, kind="stable")].tolist() == ["금", "화", "목", "수", "월"]  # 동점은 원래 순서
ties = np.array([2, 1, 2, 1, 2, 1])
assert np.argsort(ties, kind="stable").tolist() == [1, 3, 5, 0, 2, 4]  # Q5: 같은 값끼리 원래 순서 유지
assert np.argsort(-ties, kind="stable").tolist() == [0, 2, 4, 1, 3, 5]
rng = np.random.default_rng(0)
many = rng.integers(0, 5, size=300)                     # 동점이 많은 배열
ref = sorted(range(many.size), key=many.__getitem__)    # 파이썬의 sorted는 안정 정렬
assert np.argsort(many, kind="stable").tolist() == ref  # kind="stable"은 안정 정렬이다
assert np.argsort(many, kind="mergesort").tolist() == ref == np.argsort(many, stable=True).tolist()  # stable=True도 같다
tie = np.array([3, 3, 2, 3])
assert np.argsort(tie, kind="stable").tolist() == [2, 0, 1, 3] and np.argsort(tie, kind="stable")[::-1].tolist() == [3, 1, 0, 2]  # 뒤집으면 동점 순서도 뒤집힌다
assert np.array_equal(np.sort(many, kind="stable"), np.sort(many))  # 값만 정렬하면 알고리즘 차이가 없다
nan = np.array([2.0, np.nan, 1.0])
assert np.sort(nan)[:2].tolist() == [1.0, 2.0] and np.isnan(np.sort(nan)[2])  # nan은 맨 뒤
assert np.isnan(np.sort(nan)[::-1][0])                  # 뒤집으면 nan이 맨 앞
assert np.argmax(nan) == 1 and np.argmin(nan) == 1      # argmax·argmin 모두 첫 nan의 위치

u = np.unique(np.array([[2, 1], [2, 3]]))
assert u.tolist() == [1, 2, 3] and u.ndim == 1          # Q4: 다차원은 평탄화, 결과는 정렬
vals, cnts = np.unique(np.array([[2, 1], [2, 3]]), return_counts=True)
assert vals.tolist() == [1, 2, 3] and cnts.tolist() == [1, 2, 1] and cnts.sum() == 4
assert np.unique(np.array([5, 1, 5, 1, 1]), return_counts=True)[1].tolist() == [3, 2]
assert len(np.unique(np.array([3, 1]), return_counts=True)) == 2
assert np.unique(np.array([], dtype=np.int64)).size == 0  # 빈 배열이면 빈 결과
rows = np.array([[2, 1], [2, 1], [1, 0]])
rv, rc = np.unique(rows, axis=0, return_counts=True)  # axis를 주면 행 단위로 센다
assert rv.tolist() == [[1, 0], [2, 1]] and rc.tolist() == [1, 2] and rc.sum() == 3 != rows.size
assert sorted(np.unique(np.array([3, 1, 2, 3]), sorted=False).tolist()) == [1, 2, 3]  # sorted=False는 순서를 보장하지 않으므로 값의 집합만 본다

assert np.cumsum(np.array([1, 2, 3, 4])).tolist() == [1, 3, 6, 10]
assert np.cumsum(np.array([4, 1, 3])).tolist() == list(itertools.accumulate([4, 1, 3]))
assert np.cumsum(a2).tolist() == [1, 3, 6, 10, 15, 21] and np.cumsum(a2).shape == (6,)  # 생략하면 평탄화
assert np.cumsum(a2, axis=0).tolist() == [[1, 2, 3], [5, 7, 9]] and np.cumsum(a2, axis=1).shape == (2, 3)
small = np.array([100, 100], dtype=np.int8)
wide = np.cumsum(small)
assert wide.tolist() == [100, 200] and wide.dtype.kind == "i" and wide.dtype.itemsize > 1  # int8은 기본 정수로 올려 누적
assert np.cumsum(small, dtype=np.int8).tolist() == [100, -56]  # dtype을 지정하면 한 바퀴 돈다
bc = np.cumsum(np.array([True, True, False]))
assert bc.tolist() == [1, 2, 2] and bc.dtype.kind == "i" and bc.dtype.itemsize > 1  # bool은 정수가 된다
assert np.cumsum(np.array([1, 2], dtype=np.int32)).dtype.itemsize >= np.dtype(np.int_).itemsize  # 좁은 부호 있는 정수도 올린다

assert np.argmax(np.array([3, 9, 9, 1])) == 1 and np.argmin(np.array([2, 0, 0])) == 1  # 동점이면 첫 번째
g = np.array([[1, 9], [9, 2]])
assert np.argmax(g) == 1                                # Q3: 평탄화한 [1, 9, 9, 2]에서 첫 9의 위치
assert np.argmax(g, axis=0).tolist() == [1, 0] and np.argmax(g, axis=1).tolist() == [1, 0]
assert np.argmax(g, axis=0).shape == (2,) and np.argmax(a2, axis=1).shape == (2,)  # axis가 사라진 모양
assert tuple(int(i) for i in np.unravel_index(np.argmax(g), g.shape)) == (0, 1)
assert g.max() == 9 and g.flat[np.argmax(g)] == 9
assert np.argmax(np.array([False, True, True])) == 1 and np.argmax(np.array([False, False, False])) == 0  # True가 없으면 0
try:
    np.argmax(np.array([], dtype=bool))
    raise SystemExit("빈 배열의 argmax는 ValueError여야 한다")
except ValueError:
    assert not np.array([], dtype=bool).any()            # any() 검사는 빈 배열에서도 안전하다

flag = np.array([True, False, True, False])
assert np.where(flag, 10, 20).tolist() == [10, 20, 10, 20]
assert np.where(flag, np.array([1, 2, 3, 4]), 0).tolist() == [1, 0, 3, 0]
assert np.where(np.array([[True, False], [False, True]]), np.array([1, 2]), 0).tolist() == [[1, 0], [0, 2]]  # 브로드캐스팅
assert np.where(flag, 1, 2.5).dtype == np.float64 and np.where(flag, 1, 2).dtype.kind == "i"  # x, y를 담는 dtype
z = np.array([0.0, 2.0, 4.0])
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    res = np.where(z != 0, 1 / z, 0)
assert res.tolist() == [0.0, 0.5, 0.25] and [w.category for w in caught] == [RuntimeWarning]  # 안 고른 쪽도 계산된다
one = np.where(np.array([0, 2, 0, 3]))
assert isinstance(one, tuple) and len(one) == 1 and one[0].tolist() == [1, 3]  # 인자 하나는 위치
assert all(np.array_equal(p, q) for p, q in zip(one, np.nonzero(np.array([0, 2, 0, 3]))))  # nonzero와 같다
two = np.where(a2 > 3)
assert len(two) == 2 and two[0].tolist() == [1, 1, 1] and two[1].tolist() == [0, 1, 2]  # 축마다 위치 배열 하나

sales = np.array([12, 7, 20, 7, 20, 15, 9])
assert np.cumsum(sales)[-1] == sales.sum() == 90 and np.argmax(sales) == 2
assert np.unique(sales, return_counts=True)[1].tolist() == [2, 1, 1, 1, 2]
assert np.where(sales >= 15, "많음", "적음").tolist() == ["적음", "적음", "많음", "적음", "많음", "많음", "적음"]
tot = np.cumsum(np.array([12, 7, 20, 7, 18, 15, 9]))
assert int(np.argmax(tot >= 60)) == 4 and not (tot >= 100).any()  # 실습 2와 도전
print("quiz ok")
