# 벡터 연산, 브로드캐스팅, 집계(sum, mean, axis)
import numpy as np

np.set_printoptions(precision=3, suppress=True)  # 보이는 자릿수만 고정한다

a = np.array([[1, 2, 3], [4, 5, 6]])  # shape (2, 3)
print(a + a, a * 2)  # 요소별 연산, 파이썬 수 2는 모든 원소에 적용된다
print(np.arange(3) / 2, np.arange(3) // 2, (np.arange(3) + 0.5).dtype)  # /는 실수, //는 정수, 정수+실수는 실수
print(np.array([100], dtype=np.int8) * 2)  # 고정 폭 정수는 범위를 넘으면 오류 없이 한 바퀴 돈다

b = np.array([10, 20, 30])  # shape (3,)
print(a.shape, b.shape, (a + b).shape)  # (2, 3)과 (3,): 오른쪽 끝 3이 같아 (1, 3)으로 보고 늘린다
print(a + b)
c = np.array([100, 200])  # shape (2,)
try:
    a + c  # 오른쪽 끝 3과 2가 다르고 둘 다 1이 아니다
except ValueError as e:  # 메시지는 버전마다 달라 이름만 찍는다
    print(type(e).__name__)
print(a + c[:, np.newaxis])  # (2,)를 (2, 1)로 만들면 (2, 3)과 맞는다
table = np.arange(1, 4).reshape(3, 1) * np.arange(1, 5)  # (3, 1) * (4,) -> (3, 4)
print(table)

print(a.sum(), a.mean())  # axis가 없으면 전체
print(a.sum(axis=0), a.sum(axis=1))  # axis=0은 열마다, axis=1은 행마다 하나
print(a.mean(axis=0), a.mean(axis=1).shape)
print(a / a.sum(axis=1, keepdims=True))  # 합친 축을 길이 1로 남기면 바로 나눌 수 있다
