# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
import numpy as np

L = [1, 2, 3, 4]
M = L[1:3]
M[0] = 99
assert L == [1, 2, 3, 4]                                # Q1: 리스트 슬라이스는 새 리스트라 원본은 그대로

mixed = np.array([1, 2.5, True])
assert mixed.dtype == np.float64 and mixed.tolist() == [1.0, 2.5, 1.0]  # Q2: 하나의 dtype(float64)으로 맞춘다
assert np.array([1, "a"]).dtype.kind == "U" and np.array([1, "a"])[0] == "1"  # 정수와 문자열을 섞으면 문자열 dtype
try:
    np.array([1, "a"]) + 1
    raise SystemExit("문자열 배열에 숫자를 더하면 TypeError여야 한다")
except TypeError:
    pass
assert np.array([1, 2, 3]).dtype.kind == "i"
for bad in (lambda: np.array(1, 2, 3), lambda: np.zeros(2, 3)):
    try:
        bad()
        raise SystemExit("리스트·튜플 없이 쓰면 TypeError여야 한다")
    except TypeError:
        pass                                            # 둘째 자리는 dtype이라 TypeError
try:
    np.array([[1, 2], [3]])
    raise SystemExit("길이가 다른 중첩 리스트는 ValueError여야 한다")
except ValueError:
    pass

assert np.zeros((2, 3)).reshape(3, -1).shape == (3, 2)  # 6개 원소를 3줄로 나누면 줄마다 2개
assert np.zeros((2, 3)).dtype == np.float64 and np.zeros(2, dtype=np.int32).dtype == np.int32
try:
    np.arange(10).reshape(3, 4)
    raise SystemExit("원소 수가 다르면 ValueError여야 한다")
except ValueError:
    pass                                                # Q3: 10개를 3x4=12칸에 담을 수 없다
try:
    np.arange(12).reshape(-1, -1)
    raise SystemExit("-1은 한 번만 쓸 수 있다")
except ValueError:
    pass

assert np.arange(0, 2.1, 0.3).size == 8                 # Q4: 끝점 2.1이 포함되어 8개
assert abs(np.arange(0, 2.1, 0.3)[-1] - 2.1) < 1e-9
assert 2.1 / 0.3 > 7                                    # (stop - start) / step이 7보다 살짝 커서 올림하면 8
assert np.arange(0, 10, 3).tolist() == [0, 3, 6, 9]     # 정수 step은 range와 같다
assert np.linspace(0, 2.1, 8).size == 8 and np.linspace(0, 1, 5)[-1] == 1.0  # linspace는 개수를 정하고 끝점을 포함

six = np.arange(6)
view = six.reshape(2, 3)
view[0, 0] = 9
assert six[0] == 9 and np.shares_memory(six, view)      # Q5: 연속 배열의 reshape는 뷰라 원본도 바뀐다
assert view.base is six                                 # .base는 메모리를 가진 배열을 가리킨다
assert six.reshape(3, 2).shape == (3, 2) and six.shape == (6,)  # reshape는 원본의 shape를 바꾸지 않는다
transposed = np.arange(6).reshape(2, 3).T
assert transposed.flags["F_CONTIGUOUS"] and not transposed.flags["C_CONTIGUOUS"]  # 빈틈은 없지만 열 우선이다
assert not np.shares_memory(transposed, transposed.reshape(-1))  # 행 우선이 아니면 reshape가 복사일 수 있다
assert np.shares_memory(transposed, transposed.reshape(3, 2))   # 모양에 따라서는 뷰이기도 하다
assert np.arange(6).reshape(2, 3).flags["C_CONTIGUOUS"] and np.shares_memory(six, six.reshape(2, 3))
empty_src = np.arange(3)
empty_view = empty_src[5:]
assert empty_view.base is empty_src and empty_view.size == 0 and not np.shares_memory(empty_src, empty_view)  # 빈 뷰는 데이터 영역이 없다
zero_rows = np.zeros((0, 3))
assert zero_rows.reshape(3, 0).size == 0 and not np.shares_memory(zero_rows, zero_rows.reshape(3, 0))  # 같은 원본의 빈 reshape
assert np.shares_memory(empty_src, empty_src[1:])
assert np.array(5).shape == () and np.array([5]).shape == (1,)
assert np.array([1, 2, 3]).shape == (3,) and np.array([[1, 2, 3]]).shape == (1, 3)
print("quiz ok")
