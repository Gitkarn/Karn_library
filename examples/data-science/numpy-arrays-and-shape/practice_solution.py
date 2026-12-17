import numpy as np

numbers = np.arange(1, 13)
print(numbers.shape, numbers.size)

seats = numbers.reshape(3, -1)
print(seats.shape)
print(seats)

empty = np.zeros(seats.shape, dtype=np.int32)
print(empty.dtype, empty.shape)

# 도전 1
try:
    numbers.reshape(5, -1)  # 12는 5로 나누어떨어지지 않는다
except ValueError as e:
    print(type(e).__name__)
