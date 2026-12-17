# NumPy 배열 만들기와 모양: ndarray, dtype, shape, 만드는 함수, reshape
import numpy as np

np.set_printoptions(precision=3, suppress=True)  # 보이는 자릿수만 고정한다(값은 그대로)

nums = [1, 2, 3]
a = np.array(nums)
print(a * 2, nums * 2)  # 배열의 *는 요소별 곱, 리스트의 *는 반복
print(a.shape, a.ndim, a.size, a.dtype.kind)  # kind 'i'는 정수(비트 수는 플랫폼마다 달라 이름은 찍지 않는다)
print(np.array([1, 2.5, True]), np.array([1, 2.5, True]).dtype)  # 섞으면 모두를 담는 dtype 하나로 맞춘다

grid = np.array([[1, 2, 3], [4, 5, 6]])  # 중첩 리스트는 2차원
print(grid.shape, grid.ndim, grid.size)
print(np.zeros((2, 3)), np.ones(2, dtype=np.int32), np.ones(2, dtype=np.int32).dtype)
print(np.arange(0, 10, 3), np.linspace(0, 1, 5))
print(np.arange(0, 2.1, 0.3).size)  # 7개일 것 같지만 8개: 끝점 2.1이 들어온다(실수 step 주의)

six = np.arange(6)
two_by_three = six.reshape(2, 3)  # 원소 수 6은 그대로, 모양만 바꾼다
print(two_by_three, six.reshape(3, -1).shape, six.shape)
two_by_three[0, 0] = 99
print(six, np.shares_memory(six, two_by_three))  # 같은 메모리를 보는 뷰
try:
    six.reshape(4, 2)
except ValueError as e:  # 메시지는 버전마다 달라 이름만 찍는다
    print(type(e).__name__)
