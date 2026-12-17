# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
import warnings

import numpy as np

x = np.arange(6)
for name, got in (("slice", x[1:3]), ("step", x[::2]), ("reshape", x.reshape(2, 3)), ("mask", x[x > 2]), ("fancy", x[[0, 1]])):
    assert np.shares_memory(x, got) == (name in ("slice", "step", "reshape"))  # Q1: 2강 복습, 마스크·정수 목록만 복사
assert not np.shares_memory(x, x[1])                    # 원소 하나는 배열이 아니라 값이다

a = np.array([[1, 2, 3], [4, 5, 6]])
assert (np.zeros((4, 1)) + np.zeros(3)).shape == (4, 3)  # Q2: (4, 1)과 (3,) -> (4, 3)
assert np.broadcast_shapes((4, 1), (3,)) == (4, 3)
assert np.broadcast_shapes((2, 3), (3,)) == (2, 3) and np.broadcast_shapes((3,), (1,)) == (3,)
assert np.broadcast_shapes((2, 1), (1, 3)) == (2, 3) and np.broadcast_shapes((5, 1, 3), (4, 1)) == (5, 4, 3)
assert np.broadcast_shapes((1, 3), (0, 3)) == (0, 3)     # 길이 1은 0에도 맞춰진다
for left, right in (((2, 3), (2,)), ((3,), (2,)), ((2, 3), (3, 2))):
    try:
        np.broadcast_shapes(left, right)
        raise SystemExit("브로드캐스팅할 수 없는 모양은 ValueError여야 한다")
    except ValueError:
        pass                                            # Q3: 오른쪽 끝부터 비교해 같지도 1도 아니면 오류
for bad in (lambda: a + np.array([100, 200]), lambda: np.arange(3) + np.arange(2)):
    try:
        bad()
        raise SystemExit("모양이 맞지 않으면 ValueError여야 한다")
    except ValueError:
        pass
assert (a + np.array([100, 200])[:, np.newaxis]).tolist() == [[101, 102, 103], [204, 205, 206]]
assert (a + np.array([100, 200]).reshape(2, 1)).tolist() == [[101, 102, 103], [204, 205, 206]]
assert np.array([100, 200])[:, np.newaxis].shape == (2, 1) and np.array([100, 200])[np.newaxis].shape == (1, 2)
assert (a + np.array([10, 20, 30])).tolist() == [[11, 22, 33], [14, 25, 36]]

assert a.sum(axis=0).tolist() == [5, 7, 9] and a.sum(axis=1).tolist() == [6, 15]  # Q4: axis=0은 0번 축을 없앤다
assert a.sum(axis=0).shape == (3,) and a.sum(axis=1).shape == (2,) and a.sum(axis=1, keepdims=True).shape == (2, 1)
assert a.sum() == 21 and a.mean() == 3.5
assert np.arange(24).reshape(2, 3, 4).sum(axis=1).shape == (2, 4) and a.sum(axis=-1).tolist() == [6, 15]
try:
    a.sum(axis=2)
    raise SystemExit("없는 축은 AxisError여야 한다")
except np.exceptions.AxisError as e:
    assert isinstance(e, ValueError)                    # AxisError는 ValueError의 하위 종류

ints = np.array([1, 2, 3])
assert (ints / 2).tolist() == [0.5, 1.0, 1.5] and (ints // 2).tolist() == [0, 1, 1]  # Q5
assert (ints / 2).dtype == np.float64 and (ints // 2).dtype.kind == "i"
assert ints.mean() == 2.0 and ints.mean().dtype == np.float64   # 정수 배열의 mean은 float64
assert np.array([1, 2], dtype=np.float32).mean().dtype == np.float32  # 실수 입력은 그 dtype을 지킨다
assert (ints + 0.5).dtype == np.float64 and (ints * True).dtype.kind == "i"
small = np.array([100], dtype=np.int8)
assert (small * 2).tolist() == [-56] and (small * 2).dtype == np.int8   # Q6: 고정 폭 정수는 한 바퀴 돈다(배열 연산)
assert (np.array([127], dtype=np.int8) + 1).tolist() == [-128]
assert (np.array([100], dtype=np.int64) * 2).tolist() == [200]
assert (np.array([100], dtype=np.int8) + np.array([100], dtype=np.int8)).tolist() == [-56]
assert (np.array([200], dtype=np.uint8) + np.array([100], dtype=np.uint8)).tolist() == [44]
i8, i32, u8 = (np.array([7], dtype=t) for t in (np.int8, np.int32, np.uint8))
assert (i8 // i8).dtype == np.int8 and (i8 / i8).dtype == np.float64  # 같은 정수 dtype끼리의 //는 그 dtype
assert (i8 // i32).dtype == np.int32 and (i8 // u8).dtype == np.int16  # 다른 정수 dtype은 둘을 담는 dtype
assert (np.array([3], dtype=np.int64) // np.array([2], dtype=np.uint64)).dtype == np.float64
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    assert (np.array([-128], dtype=np.int8) // -1).tolist() == [-128]
assert [w.category for w in caught] == [RuntimeWarning]  # //는 한 바퀴 돌면서 경고를 낸다
try:
    np.array([2], dtype=np.int8) ** -1
    raise SystemExit("정수 음수 지수는 ValueError여야 한다")
except ValueError:
    pass
try:
    small * 200
    raise SystemExit("int8 범위를 벗어난 파이썬 수는 OverflowError여야 한다")
except OverflowError:
    pass                                                # 범위 밖의 파이썬 수는 한 바퀴 돌지 않고 오류

shared = np.array([1, 2, 3])
alias = shared
alias += 1
assert shared.tolist() == [2, 3, 4]                     # +=는 제자리라 같은 배열을 가리키는 이름에도 보인다
alias = alias + 1
assert shared.tolist() == [2, 3, 4] and alias.tolist() == [3, 4, 5]  # +는 새 배열
try:
    ints += 1.5
    raise SystemExit("정수 배열에 실수를 제자리로 더하면 TypeError여야 한다")
except TypeError as e:
    assert type(e).__name__ == "UFuncTypeError"

assert (a * a).tolist() == [[1, 4, 9], [16, 25, 36]]     # *는 요소별 곱이다
assert (a @ a.T).tolist() == [[14, 32], [32, 77]]       # 행렬 곱은 @ (다음 과정에서)
assert [1, 2] + [3] == [1, 2, 3] and (np.array([1, 2]) + np.array([3, 3])).tolist() == [4, 5]
m = np.array([[80, 90, 70], [60, 75, 80], [100, 90, 90]])
wrong = m - m.mean(axis=1)
right = m - m.mean(axis=1, keepdims=True)
assert wrong.shape == right.shape == (3, 3) and not np.array_equal(wrong, right)  # 정사각형이라 오류 없이 틀린다
assert np.array_equal(right, m - m.mean(axis=1)[:, np.newaxis])
assert np.array_equal(m - m.mean(axis=0), np.array([[0, 5, -10], [-20, -10, 0], [20, 5, 10]]))
nan_arr = np.array([1.0, np.nan, 3.0])
assert np.isnan(nan_arr.sum()) and np.isnan(nan_arr.mean()) and np.nanmean(nan_arr) == 2.0
assert np.isclose(0.1 + 0.2, 0.3) and 0.1 + 0.2 != 0.3
print("quiz ok")
