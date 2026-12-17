# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
import numpy as np

a = np.arange(6)
b = a.reshape(2, 3)
assert a.shape == (6,) and b.shape == (2, 3)            # Q1: 1강 복습, reshape는 원본의 shape를 바꾸지 않는다

a = np.arange(10)
b = a[2:5]
b[0] = 99
assert a[2] == 99 and np.shares_memory(a, b)            # Q2: 슬라이스는 뷰
assert b.base is a                                      # 메모리를 가진 배열 a를 가리킨다

a = np.arange(10)
for name, got in (("slice", a[2:5]), ("fancy", a[[2, 3, 4]]), ("mask", a[a > 3]), ("copy", a.copy())):
    assert np.shares_memory(a, got) == (name == "slice")  # Q3: 메모리를 공유하는 것은 슬라이스뿐

grid = np.arange(12).reshape(3, 4)
assert np.array_equal(grid[0:2, 1:3], [[1, 2], [5, 6]])
assert not np.shares_memory(grid, grid[:, [0, 2]])      # 슬라이스와 목록을 섞으면 복사
assert np.shares_memory(grid, grid[1]) and np.shares_memory(grid, grid[:, 1])
assert grid[1, 2] == 6 and grid[1][2] == 6 and not isinstance(grid[1, 2], np.ndarray)  # 원소 하나는 배열이 아니다
assert grid[:, 1].shape == (3,) and grid[:, 1:2].shape == (3, 1)
assert grid[:, 5:].shape == (3, 0) and grid[5:].shape == (0, 4)  # 범위를 벗어난 슬라이스는 빈 결과
for bad in (lambda: grid[3], lambda: grid[0, 4], lambda: grid[np.array([True, False])]):
    try:
        bad()
        raise SystemExit("범위 밖 정수와 길이가 맞지 않는 마스크는 IndexError여야 한다")
    except IndexError:
        pass
assert grid[a[:3] > 100].shape == (0, 4)                # 거른 결과가 비어도 오류가 아니다
copied = grid[:, [0, 2]]
assert not np.shares_memory(grid, copied)               # 복사이지만 .base는 None이 아닐 수 있어 shares_memory로 판정한다
assert copied.base is not None
chain = np.arange(6)
chain[chain > 2][0] = 100
assert chain.tolist() == [0, 1, 2, 3, 4, 5]             # 꺼낸 복사본에 대입했으므로 원본은 그대로
chain[chain > 2] = 100
assert chain.tolist() == [0, 1, 2, 100, 100, 100]       # 마스크에 직접 대입하면 원본이 바뀐다
chain[[0, 1]] = 7
assert chain.tolist() == [7, 7, 2, 100, 100, 100]       # 목록에 대입해도 원본이 바뀐다
fancy = chain[[0, 1]]
fancy[0] = -1
assert chain[0] == 7                                    # 꺼낸 팬시 결과는 복사
owned = chain[1:3].copy()
owned[0] = -5
assert chain[1] == 7 and not np.shares_memory(chain, owned)  # 독립된 복사는 .copy()

x = np.arange(5)
x[x > 2] = 0
assert x.tolist() == [0, 1, 2, 0, 0]                    # Q5: 마스크 대입은 원본을 제자리에서 바꾼다

v = np.array([1, 2, 3, 4])
assert v[(v > 1) & (v < 4)].tolist() == [2, 3]
assert v[(v < 2) | (v > 3)].tolist() == [1, 4] and v[~(v > 2)].tolist() == [1, 2]
for bad in (lambda: v[v > 1 and v < 4], lambda: 1 < v < 4, lambda: v == 2 or v == 3, lambda: bool(v == 2)):
    try:
        bad()
        raise SystemExit("원소가 둘 이상인 배열의 참/거짓은 ValueError여야 한다")
    except ValueError:
        pass                                            # Q4: and·or·chain 비교·if는 배열 전체를 bool 하나로 만들려다 실패
assert (v == 2).dtype == np.bool_ and (v == 2).tolist() == [False, True, False, False]
assert bool(np.array([5])) is True                      # 원소 하나짜리는 되지만 의존하지 않는다
assert np.array_equal(v, [1, 2, 3, 4]) and (v == [1, 2, 3, 4]).all()
one, one_nested = np.array([1]), np.array([[1]])
assert (one == one_nested).all() and not np.array_equal(one, one_nested)  # shape가 다르면 array_equal만 거짓
assert (one == one_nested).shape == (1, 1)
assert (np.zeros((2, 1)) == np.zeros((1, 3))).shape == (2, 3)  # 배열끼리의 비교 결과는 브로드캐스팅된 shape
assert np.arange(3)[np.array([], dtype=bool)].shape == (0,) and grid[np.array([], dtype=bool)].shape == (0, 4)
assert np.arange(3)[v[:0] > 1].size == 0                # 길이 0인 1차원 마스크는 오류 없이 빈 결과
assert grid[:, np.array([], dtype=bool)].shape == (3, 0)
for bad_mask in (np.array([True, False]), np.array([True] * 4)):
    try:
        np.arange(3)[bad_mask]
        raise SystemExit("비어 있지 않은 마스크의 길이가 다르면 IndexError여야 한다")
    except IndexError:
        pass
for bad_2d in (np.zeros((3, 3), dtype=bool), np.zeros((2, 4), dtype=bool), grid[5:, :2] > 0):
    try:
        grid[bad_2d]
        raise SystemExit("각 축의 길이가 다른 2차원 마스크는 IndexError여야 한다(빈 마스크 (0, 2)도)")
    except IndexError:
        pass
assert grid[grid[5:, :] > 0].shape == (0,) and grid[np.zeros((3, 4), dtype=bool)].shape == (0,)  # 모양 (0, 4)와 (3, 4) 마스크는 빈 결과
owner = np.arange(3)
empty_view = owner[5:]
assert empty_view.base is owner and empty_view.size == 0 and not np.shares_memory(owner, empty_view)  # 같은 원본의 빈 뷰
assert np.shares_memory(owner, owner[1:])
assert np.count_nonzero(v > 1) == (v > 1).sum() == 3
nan = np.array([1.0, np.nan])
assert (nan == nan).tolist() == [True, False] and np.isnan(nan).tolist() == [False, True]  # nan은 자기 자신과도 다르다
assert grid[grid[:, 0] > 3].tolist() == [[4, 5, 6, 7], [8, 9, 10, 11]]
assert grid[[2, 0, 2]].tolist() == [[8, 9, 10, 11], [0, 1, 2, 3], [8, 9, 10, 11]]  # 순서와 중복을 마음대로
print("quiz ok")
